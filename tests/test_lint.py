import contextlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'deslopify/scripts'))
import deslopify
import rules

CORPUS = ROOT / 'tests/corpus'
CHECKS = deslopify.load_checks()
CLI = ROOT / 'deslopify/scripts/deslopify.py'


def ids(text, kind='prose'):
    return [f['check'] for f in deslopify.scan(text, kind, CHECKS)]


def sample_kind(check, sample):
    if check['target'] == 'prose' or sample.startswith('#'):
        return 'prose'
    return 'style' if re.match(r'\.?[\w-]* ?\{|\.\w', sample) else 'markup'


def cli(*args, stdin=''):
    return subprocess.run([sys.executable, str(CLI), *args], input=stdin, capture_output=True,
                          encoding='utf-8', env={'PYTHONIOENCODING': 'utf-8'})


class CheckTests(unittest.TestCase):
    def test_every_check_points_to_a_rule_and_has_both_kinds_of_sample(self):
        known = {r['id'] for r in rules.load_rules()}
        self.assertEqual(len({c['id'] for c in CHECKS}), len(CHECKS))
        for check in CHECKS:
            with self.subTest(check=check['id']):
                self.assertIn(check['rule'], known)
                self.assertIn(check['severity'], deslopify.SEVERITIES)
                self.assertTrue(check['hits'] and check['misses'])

    def test_each_check_fires_on_hits_and_not_on_misses(self):
        for check in CHECKS:
            for field, expected in (('hits', True), ('misses', False)):
                for sample in check[field]:
                    with self.subTest(check=check['id'], sample=sample):
                        self.assertEqual(check['id'] in ids(sample, sample_kind(check, sample)), expected)

    def test_punctuation_and_literal_words_are_not_flagged(self):
        self.assertEqual(ids((CORPUS / 'human.md').read_text(encoding='utf-8')), [])

    def test_phrase_wrapped_across_lines_but_not_paragraphs(self):
        self.assertIn('worth-noting', ids("It's important to\nnote that it failed."))
        self.assertNotIn('worth-noting', ids("It's important to\n\nnote that it failed."))

    def test_curly_apostrophe_and_position(self):
        finding, = deslopify.scan('Ok.\n  It’s worth noting that x.', checks=CHECKS)
        self.assertEqual((finding['line'], finding['column']), (2, 3))

    def test_quotes_code_and_struck_text_are_skipped(self):
        slop = "Great question! It's worth noting that x."
        for text in (f'> {slop}', f'`{slop}`', f'```\n{slop}\n```', f'~~~\n{slop}'):
            with self.subTest(text=text):
                self.assertEqual(ids(text), [])
        self.assertEqual(ids(f'<del>{slop}</del><code>{slop}</code><!-- {slop} -->', 'markup'), [])

    def test_ignore_comments(self):
        line = 'The result? Speed.'
        self.assertEqual(ids(f'{line} <!-- deslopify-ignore -->'), [])
        self.assertEqual(ids(f'<!-- deslopify-ignore-next-line self-answered-teaser -->\n{line}'), [])
        self.assertEqual(ids(f'{line} <!-- deslopify-ignore placeholder -->'), ['self-answered-teaser'])


class BeforeAfterTests(unittest.TestCase):
    """Whole documents, written for this repository (illustrative, not model output)."""

    def read(self, name):
        return (CORPUS / name).read_text(encoding='utf-8')

    def test_before_is_flagged_and_after_is_clean(self):
        expected = {
            'email.before.eml': {'finds-you-well', 'worth-noting', 'tracking-param', 'chatbot-signoff'},
            'report.before.md': {'chatbot-preamble', 'worth-noting', 'citation-token'},
            'landing.before.html': {'gradient-text', 'purple-gradient', 'fast-paced-world', 'not-just-but',
                                    'inflated-word', 'emoji-heading', 'unsupported-superlative',
                                    'lorem-ipsum', 'dead-link'},
        }
        for name, checks in expected.items():
            with self.subTest(file=name):
                self.assertEqual(set(ids(self.read(name), deslopify.kind_of(name))), checks)
                after = name.replace('.before.', '.after.')
                self.assertEqual(ids(self.read(after), deslopify.kind_of(after)), [])

    def test_safe_fixes_produce_the_reviewed_text(self):
        for name in ('email.before.eml', 'report.before.md'):
            with self.subTest(file=name):
                before = self.read(name)
                result = deslopify.fix(before, checks=CHECKS)
                self.assertEqual(result, self.read(name.replace('.before.', '.after.')))
                self.assertEqual(deslopify.fix(result, checks=CHECKS), result)

    def test_fix_leaves_judgment_calls_alone(self):
        text = self.read('landing.before.html')
        self.assertEqual(deslopify.fix(text, 'markup', CHECKS), text)

    def test_fix_keeps_query_strings_and_line_endings(self):
        self.assertEqual(deslopify.fix('x https://a.example/?utm_source=openai&id=2', checks=CHECKS),
                         'x https://a.example/?utm_source=openai&id=2')
        self.assertEqual(deslopify.fix('Great question! Yes.\r\nNo.\r\n', checks=CHECKS), 'Yes.\r\nNo.\r\n')


class FixSafetyTests(unittest.TestCase):
    def test_meaningful_text_is_not_deleted(self):
        for text, kind in (
            ("I hope you're doing well, and that the move went fine.", 'prose'),
            ('Can you make it? Absolutely! See you there.', 'prose'),
            ("Sure, here's the address: 4 Elm St.", 'prose'),
            ("Let me know if you'd like me to cancel the order.", 'prose'),
            ('const msg = "x";\nGreat question! y', 'code'),
        ):
            with self.subTest(text=text):
                self.assertEqual(deslopify.fix(text, kind, CHECKS), text)

    def test_markup_survives(self):
        for before, after in (
            ('<p>Yes. I hope this helps!</p>', '<p>Yes. </p>'),
            ('<dd>I hope this helps!</dd></div>', '<dd></dd></div>'),
            ("<p>It's <b>important</b> to note that x.</p>", "<p>It's <b>important</b> to note that x.</p>"),
            ('<p>It’s worth noting that <b>x</b>.</p>', '<p><b>x</b>.</p>'),
        ):
            with self.subTest(before=before):
                self.assertEqual(deslopify.fix(before, 'markup', CHECKS), after)

    def test_mixed_case_names_are_not_recapitalized(self):
        self.assertEqual(deslopify.fix("It's worth noting that iOS 17 is required.", checks=CHECKS),
                         'iOS 17 is required.')

    def test_tracking_parameter_before_a_full_stop(self):
        self.assertEqual(deslopify.fix('See https://a.example/x?utm_source=chatgpt.com.', checks=CHECKS),
                         'See https://a.example/x.')


class CliTests(unittest.TestCase):
    def test_exit_codes_and_json(self):
        self.assertEqual(cli('check', stdin='All good.').returncode, 0)
        info = 'A seamless tool.'
        self.assertEqual(cli('check', stdin=info).returncode, 0)
        self.assertEqual(cli('check', '--fail-on', 'info', stdin=info).returncode, 1)
        result = cli('check', '--format', 'json', str(CORPUS / 'email.before.eml'))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)[0]['rule'], 'cut-email-throat-clearing')
        self.assertEqual(cli('check', 'no-such-file.md').returncode, 2)

    def test_fix_prints_diffs_or_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'a.md'
            path.write_text('Great question! Yes.\n')
            self.assertEqual(cli('fix', str(path)).stdout, 'Yes.\n')
            self.assertIn('+Yes.', cli('fix', '--diff', str(path)).stdout)
            self.assertEqual(path.read_text(), 'Great question! Yes.\n')
            cli('fix', '--write', str(path))
            self.assertEqual(path.read_text(), 'Yes.\n')

    def test_explain(self):
        self.assertIn('no-model-artifacts', cli('explain', 'citation-token').stdout)
        self.assertEqual(cli('explain', 'nope').returncode, 2)

    def test_unknown_company_or_model_warns(self):
        script = str(ROOT / 'deslopify/scripts/rules.py')
        for args, warned in ((['--company', 'opneai'], True), (['--company', 'openai', '--model', 'nope'], True),
                             (['--company', 'openai', '--model', 'gpt-5.5'], False)):
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, script, 'select', *args], capture_output=True)
                self.assertEqual(result.returncode, 0)
                self.assertEqual(b'Warning' in result.stderr, warned)

    def test_runs_from_an_installed_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory) / 'deslopify'
            shutil.copytree(ROOT / 'deslopify', installed, ignore=shutil.ignore_patterns('__pycache__'))
            result = subprocess.run([sys.executable, str(installed / 'scripts/deslopify.py'), 'explain',
                                     'placeholder'], cwd=directory, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
