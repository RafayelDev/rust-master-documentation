# Working on the documentation

This page describes how a lesson moves from an entry in the curriculum to the `done` status. Writing rules are in the [editorial standard](editorial/STYLE-GUIDE.en.md); the list of automated checks is in [RULES.md](editorial/RULES.md).

## What to install

- Python 3.11 or newer: the checking tool is written in it and needs no third-party packages.
- Rust through rustup: without `rustc` the code examples are not checked, and the check says so (COD008).

Run all commands from any folder inside the repository:

```console
$ python tools/editorial/cli.py check
```

## Working on a lesson

1. Find the lesson in `editorial/data/curriculum.toml`. If it is missing, add an entry to the right chapter: id, title in both languages, level.
2. Create the files with `python tools/editorial/cli.py new <id>`. This produces `NN-id.md` and `NN-id.en.md` with metadata and the required sections, and updates the chapter's table of contents.
3. Write the Russian version following the standard. The `<!-- hint: ... -->` comments in the template explain what each section needs; delete them as you go.
4. Check the file: `python tools/editorial/cli.py check path/to/file.md`. Fix every error. Fix each warning or disable it with a reason.
5. Translate the lesson into the `.en.md` file. Then mark the translation: `python tools/editorial/cli.py mark-translated path/to/file.en.md`.
6. Change `status: draft` to `status: review` and run `check` again. At this status errors are not allowed and placeholders count as errors.
7. A reviewer goes through the checklist in the standard, sets `status: done` and the date `reviewed: YYYY-MM-DD`.
8. Run `python tools/editorial/cli.py sync` and `python tools/editorial/cli.py report`: this refreshes the tables of contents, the glossary and the reports in `quality/`.

## Commands

| Command | What it does |
|---|---|
| `check [PATH...]` | Checks files together with their translations. Without arguments, the whole documentation. |
| `check --no-code` | The same without compiling examples. |
| `check --cargo` | Also runs `cargo test` for packages in `18-PRACTICE`. |
| `check --strict` | Exit code 1 on warnings too. |
| `new <id>` | Creates an RU/EN pair from the template. |
| `sync` | Refreshes generated tables of contents between `editorial:begin` and `editorial:end` markers. |
| `report` | Runs the full check and generates `quality/*.md`, the glossary, the term table and `RULES.md`. |
| `mark-translated FILE.en.md` | Records the checksum of the original and saves a snapshot of it. |
| `translation-diff FILE.md` | Shows how the original changed since the last translation. |
| `explain CODE` | Explains a rule: why it exists and how to fix it. |
| `term WORD` | Looks a term up in the dictionary. |
| `stats FILE.md` | Shows text metrics: word count, sentence length, reading time. |
| `scaffold` | Creates missing chapter and section READMEs from the curriculum. |

## Statuses

| Status | Meaning | What becomes stricter |
|---|---|---|
| `draft` | Draft | Placeholders and hints are advice only; a missing translation is advice. |
| `review` | Ready for review | Placeholders are errors; a translation is required. |
| `done` | Reviewed by a person | The `reviewed` date is required. |

## False positives

The checks rely on heuristics and are sometimes wrong. If a rule fires on good text, disable it for one block and write the reason in the same comment:

```text
<!-- editorial: disable-next-line STY005 — the rule is repeated word for word on purpose -->
```

To disable a rule for a whole file, add `editorial_disable: [STY007]` to the metadata. If a rule misfires often, adjust the threshold in `editorial.toml` or the pattern in `editorial/data/style-rules.toml`, and record the change in [CHANGELOG.md](CHANGELOG.md).

## Testing the tool

After changing code in `tools/editorial`, run the tests:

```console
$ python -m unittest discover -s tools/editorial/tests -v
```

The tests create a temporary repository with the real settings, write documents with known violations and check which rules fire.
