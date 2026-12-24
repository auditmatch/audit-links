# Contributing to auditmatch/audit-links

Thank you for helping. You should be able to go from this page to a useful first change without asking anyone for permission or secret keys.

## Set up

### Add a record

1. Read the report and find the commit that was reviewed.
2. Copy `examples/valid.json` to `records/mainnet/project-contract--auditor.json`.
3. Fill in the fields. In `evidence`, give the page or section and the source of the contract address, so that a stranger can check it.
4. If you cannot prove the hash, leave `audited_wasm_hash` and `confidence` empty, and say in `evidence` what is missing. That record is still useful.

### Check it

You need Python 3.9 or newer and [Go](https://go.dev/dl/) 1.25 or newer.

```bash
git clone https://github.com/auditmatch/auditmatch ../auditmatch
(cd ../auditmatch && go build -o /tmp/auditmatch ./cmd/auditmatch)
python3 tools/check.py /tmp/auditmatch
```

If you cannot run this, open the pull request anyway. GitHub runs it for you.

## Pick an issue

1. Choose an open issue that is not assigned and does not depend on an unfinished one.
2. Comment that you want it, with one or two sentences on how you would do it.
3. Wait to be assigned, so that two people do not do the same work.

If there is no issue for your idea, open one before you write code.

## What an issue contains

- the problem, in two or three sentences
- the files or part of the project involved
- what is out of scope
- checks a reviewer can tick off
- the exact test to run
- anything it depends on

If one of these is missing, ask in the issue. That is our mistake, not yours.

## Rules for this project

- Every record needs a public source. No source, no record.
- Never guess a hash. Leave it empty.
- Do not copy whole audit reports here. Link to them.
- A record says what was audited. It does not say that a contract is safe or unsafe.

## Pull requests

- One issue per pull request. Write `Closes #12` in the description.
- Say what changed, why, and how you tested it.
- Add or update a test. For a bug, the test should fail without your fix.
- Update the README if you changed what the project can do.
- You may use AI tools, but you must understand and be able to explain every line you submit.

A maintainer reviews each pull request and may ask for changes. If you hear nothing for a few days, leave a comment.

By contributing, you agree that your work is released under the [Apache License 2.0](LICENSE).
