# DevOps Template

Start a new repository with the project setup already done: pinned tools, one command that checks everything, and CI that runs the same checks. Pick only the parts you need.

## Quick start

You need [Git](https://git-scm.com/) and [Mise](https://mise.jdx.dev/getting-started.html), which installs everything else.

```sh
mise exec uv -- uvx --from copier==9.18.2 copier copy gh:merlrwx/devops-template my-app
```

Answer the questions (the defaults are fine), then follow the printed steps. They end with:

```sh
mise run check
```

If that passes, you have a working project. Run it before you push; CI runs the same checks.

## What to choose

| You are building | Choose | You get |
| --- | --- | --- |
| A Python API | `python-api` | FastAPI app, tests, Ruff, commit hooks |
| A Python API with a simple UI | `python-api-with-ui` | The same, plus a Streamlit UI |
| Anything else | `generic` | Tool pinning and the check command; you add your language's tasks |

Every project gets `mise run check` and a guard that rejects silenced lint, type and test failures unless a reviewer allows them. Everything else is optional and off by default, except commit hooks for Python projects:

- **Any project:** GitHub Actions or Forgejo Actions CI.
- **Python projects:** containers, Compose, a DevContainer, coverage limits, security scanning, releases, image publishing, Kubernetes, Flux and local k3d clusters.

Start small. You can turn an option on later, for example with `copier update --data include_github_actions=true`. Generating a project only writes files: it never deploys anything, creates cloud resources or handles secrets.

## Add your own checks

In a `generic` project, add your tasks to `mise.toml` and list them in `check`. CI picks them up without changes. For example, for Node:

```toml
[tools]
node = "22.19.0"

[tasks]
suppressions = "sh scripts/check-suppressions"
lint = "npm run lint"
test = "npm test"
check = { depends = ["suppressions", "lint", "test"] }
```

## Get template updates

From a clean branch in your project:

```sh
mise exec uv -- uvx --from copier==9.18.2 copier update
```

Review the diff, fix any conflicts and run `mise run check`. Your `README.md`, `.gitignore` and `.suppressions-allow` are never changed by updates.

## Learn more

- The [usage guide](docs/usage.md): repeatable generation from an answers file, validation and updates
- The [feature reference](docs/features.md): every option, what it depends on and the credentials it needs
- [Contributing](CONTRIBUTING.md): change the template or run your own copy
- [Releases](https://github.com/merlrwx/devops-template/releases): what changed in each version

Something unclear or broken? [Open an issue](https://github.com/merlrwx/devops-template/issues).

## License

[MIT](LICENSE)
