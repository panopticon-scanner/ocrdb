# OCRDb

A catalog of code-review findings: the codes, their domains and their default severities,
published as release bundles under `build/`.

## Checking a change

Run `make setup` once, then `make check`: the catalog validates with 0 errors, the tests pass,
and `catalog` proves that no published file changed and that the generated files match the
newest bundle. `make help` lists the words.

## How a change lands

A pull request to `main` whose `check / required` passes; the owner merges it. Nobody pushes to `main` directly.

## Rules for this repository

- A published file under `build/` never changes. A correction is a new release.
- A code's meaning changes only in a release, with its migration file.
- A change to how the catalog is rendered ships with the next release pull request.
