# Maintaining deslopify

- Start with `deslopify/SKILL.md` to apply advice, or `CONTRIBUTING.md` to change it.
- Canonical advice lives in `deslopify/rules/<writing|taste|design>/<id>.json`. Search the stable ID before adding a new rule. Preserve the ID when revising advice.
- Each rule needs a category, do/don't direction, all/company/model scope, context, rationale, one example that follows it, and one counterexample that breaks it. Do not expand an observation's scope without evidence. Examples can be illustrative; label them honestly.
- Automatic checks live in `deslopify/lint/checks.json`, each tied to a rule ID with `hits` and `misses`. Never flag punctuation as evidence of AI authorship, and only give a check a `fix` when the deletion cannot change meaning.
- Preserve existing model and harness constraints. Catalog lifecycle folders do not prove current model availability.
- Regenerate with `python3 deslopify/scripts/rules.py render` and `python3 scripts/update_readme_tree.py`. Do not hand-edit generated `fac/`, `ne-fac/`, or `references/rule-index.*` files.
- Run the checks in `CONTRIBUTING.md`. Keep the complete `deslopify/` folder installable without external Python packages.
- `scripts/propose_rule.py` handles issue-form additions and changes. `.github/workflows/rule-proposal.yml` opens a reviewable PR through a maintainer's manual run. Treat issue text as data; never execute it or interpolate it into shell commands.
- The website (`site/`) is built by `scripts/build_site.py` from the rule records and `deslopify/examples/website-copy.md`, and deploys from `main` through `.github/workflows/pages.yml`. Put rule content in the records, not in `site/index.html`. Preview with `python3 scripts/build_site.py` and open `_site/index.html`.
