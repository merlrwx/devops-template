# Contributing

## Make a change

1. Install [Mise](https://mise.jdx.dev/getting-started.html), clone the repository and run `mise install`.
2. Create a branch. Generated files live in `template/`; the questions and the rules for which files are included live in `copier.yml`.
3. Add or update a test in `tests/`.
4. Try your change. Copier includes uncommitted edits when you use `HEAD`:

   ```sh
   mise exec -- uv run copier copy --vcs-ref HEAD . /tmp/try-it
   ```

5. Run `mise run check`, then open a pull request. Use [Conventional Commits](https://www.conventionalcommits.org/) such as `feat:`, `fix:` and `docs:`.

## What belongs here

Add an option when more than one real project needs it. Keep it off by default, reject unsupported combinations with a clear message, and document it in `docs/features.md`. Do not include private hostnames, credentials or settings for one team's infrastructure.

## Release

Copier uses the newest version tag, so changes on `main` reach nobody until a release.

1. Replace the previous version in `docs/`, `template/README.md.jinja` and `tests/test_docs.py`.
2. Merge with passing CI.
3. Tag that commit `vX.Y.Z` and publish a GitHub release that says what existing projects need to do.

## Run your own copy

To maintain a version for your organisation, fork the repository, replace `merlrwx/devops-template` with your fork's name, and publish your own version tags. Projects remember which copy they came from and update from there.
