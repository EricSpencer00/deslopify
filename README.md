# deslopify
remove AI-generated -isms from your emails, website designs, or "[slop-grenades](https://noslopgrenade.com/)"

Read [the website](https://ericspencer.us/deslopify/), or start with [the skill](deslopify/SKILL.md) or [the website-copy examples](deslopify/examples/website-copy.md).

## Check a draft

Python 3, no dependencies:

```sh
python3 deslopify/scripts/deslopify.py check draft.md          # also .eml .html .css .jsx .tsx, folders, or stdin
python3 deslopify/scripts/deslopify.py fix --diff draft.md     # preview safe deletions; --write applies them
python3 deslopify/scripts/deslopify.py explain not-just-but    # why it was flagged
```

```text
$ printf 'Great question! It is worth noting that backups are deleted.' | python3 deslopify/scripts/deslopify.py check
<stdin>:1:1: warn [chatbot-preamble] “Great question!” — Assistant praise before the answer.
<stdin>:1:17: warn [worth-noting] “It is worth noting that” — Announces a point instead of making it.
2 finding(s): 0 error, 2 warn, 0 info
```

`check` exits 1 on any `warn` or `error` (`--fail-on info|error` changes that; `--format json` for tools). The phrase checks are English only. A finding is a prompt to reread, not proof that a model wrote the text: punctuation such as em dashes is never flagged, and `fix` leaves anything that needs judgment to you. Quotations and code in Markdown are skipped. To silence a line, add `<!-- deslopify-ignore -->` or `<!-- deslopify-ignore-next-line check-id -->`.

## Add a do or don't

[Fill out the rule form](https://github.com/EricSpencer00/deslopify/issues/new?template=rule.yml) with one example and one counterexample. Choose **writing**, **taste**, or **design**, and whether it applies to **all models**, **one company**, or **one model**. You can also use it to change an existing rule.

[Browse the rules](deslopify/references/rule-index.md) or read [how contributions become skill updates](CONTRIBUTING.md).

## Install and use

Copy the complete `deslopify/` folder into your project's `.agents/skills/deslopify/` directory. Keep its subfolders so linked guidance resolves.

Then include your draft and intended audience in a request such as:

```text
$deslopify Edit this draft for its audience while preserving meaning, useful facts, and needed qualifications.
```

<details>
<summary>Model catalog</summary>

[Browse all model slots and repository files](MODEL-CATALOG.md).

</details>

<details>
<summary>Related projects</summary>

Similar projects:
* [peteromallet/desloppify](https://github.com/peteromallet/desloppify) which focused on codebase management, not writing

And expands on the ideas of previous projects like:
* [shreyas-makes/deslopify](https://github.com/shreyas-makes/deslopify) 

</details>
