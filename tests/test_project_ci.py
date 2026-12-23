from pathlib import Path
import shutil
import tempfile
import unittest

import yaml
from copier import run_copy


ROOT = Path(__file__).resolve().parents[1]


class ProjectCiTemplateTests(unittest.TestCase):
    def render(self, **answers: object) -> Path:
        target = Path(tempfile.mkdtemp()) / "project"
        self.addCleanup(shutil.rmtree, target.parent, ignore_errors=True)
        run_copy(
            str(ROOT),
            str(target),
            data={"project_name": "sample-app", **answers},
            vcs_ref="HEAD",
            defaults=True,
            overwrite=True,
            unsafe=True,
        )
        return target

    def test_github_actions_are_omitted_by_default(self) -> None:
        target = self.render(project_type="python-api")

        self.assertFalse((target / ".github/workflows/ci.yml").exists())

    def test_python_api_renders_github_actions_ci(self) -> None:
        target = self.render(project_type="python-api", include_github_actions=True)

        workflow = (target / ".github/workflows/ci.yml").read_text()
        self.assertIn("pull_request:", workflow)
        self.assertIn("branches: [main]", workflow)
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertIn("timeout-minutes: 15", workflow)
        self.assertIn("uv lock; fi", workflow)
        self.assertIn("run: uv sync --locked", workflow)
        self.assertIn("run: uv run ruff check .", workflow)
        self.assertIn("run: uv run pytest", workflow)
        self.assertRegex(workflow, r"uses: actions/checkout@[0-9a-f]{40} # v")
        self.assertRegex(workflow, r"uses: astral-sh/setup-uv@[0-9a-f]{40} # v")

    def test_python_api_with_ui_renders_github_actions_ci(self) -> None:
        target = self.render(
            project_type="python-api-with-ui", include_github_actions=True
        )

        self.assertTrue((target / ".github/workflows/ci.yml").is_file())
        self.assertIn("streamlit", (target / "pyproject.toml").read_text())

    def test_generic_github_actions_runs_the_check_task(self) -> None:
        target = self.render(project_type="generic", include_github_actions=True)

        workflow = (target / ".github/workflows/ci.yml").read_text()
        self.assertRegex(workflow, r"uses: jdx/mise-action@[0-9a-f]{40} # v")
        self.assertIn("run: mise run check", workflow)
        self.assertNotIn("uv", workflow)

    def test_forgejo_actions_run_the_check_task_without_actions(self) -> None:
        for project_type in ("generic", "python-api"):
            with self.subTest(project_type=project_type):
                target = self.render(
                    project_type=project_type,
                    include_forgejo_actions=True,
                    forgejo_runner_label="ci-tools",
                )

                self.assertFalse((target / ".github").exists())
                job = yaml.safe_load(
                    (target / ".forgejo/workflows/ci.yml").read_text()
                )["jobs"]["ci"]
                self.assertEqual(job["runs-on"], "ci-tools")
                self.assertTrue(all("uses" not in step for step in job["steps"]))
                self.assertIn("sha256sum -c", job["steps"][1]["run"])
                self.assertIn("mise run check", job["steps"][2]["run"])

    def test_invalid_forgejo_runner_label_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Use a runner label"):
            self.render(include_forgejo_actions=True, forgejo_runner_label="a b")

    def test_generic_rejects_python_only_ci_modules(self) -> None:
        for option in ("include_security_scanning", "include_release_automation"):
            with (
                self.subTest(option=option),
                self.assertRaisesRegex(ValueError, "requires a Python project"),
            ):
                self.render(
                    project_type="generic", include_github_actions=True, **{option: True}
                )


if __name__ == "__main__":
    unittest.main()
