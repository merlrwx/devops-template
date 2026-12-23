from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CopierUpdateTests(unittest.TestCase):
    def run_command(self, *command: str, cwd: Path | None = None) -> str:
        result = subprocess.run(
            command,
            cwd=cwd,
            check=False,
            capture_output=True,
            text=True,
            env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1"},
        )
        if result.returncode:
            raise AssertionError(f"{command!r} failed:\n{result.stderr}")
        return result.stdout

    def test_update_uses_local_template_and_preserves_user_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            template = root / "template"
            project = root / "project"
            template.mkdir()

            (template / "copier.yml").write_text(
                "_min_copier_version: '9.0.0'\n"
                "_answers_file: .copier-answers.yml\n"
                "project_name:\n"
                "  type: str\n"
                "  default: example\n"
            )
            readme_template = template / "README.md.jinja"
            readme_template.write_text("Generated from the initial template.\n")
            (template / ".copier-answers.yml.jinja").write_text(
                f"_src_path: {template}\n"
                "_commit: {{ _copier_conf.vcs_ref }}\n"
                "project_name: {{ project_name }}\n"
            )

            self.run_command("git", "init", str(template))
            self.run_command("git", "-C", str(template), "config", "user.name", "Test User")
            self.run_command(
                "git", "-C", str(template), "config", "user.email", "test@example.invalid"
            )
            self.run_command("git", "-C", str(template), "add", ".")
            self.run_command("git", "-C", str(template), "commit", "-m", "initial template")
            self.run_command("git", "-C", str(template), "tag", "v1.0.0")

            copy_output = self.run_command(
                "copier",
                "copy",
                "--defaults",
                "--trust",
                "--answers-file",
                ".copier-answers.yml",
                "--vcs-ref",
                "v1.0.0",
                str(template),
                str(project),
            )
            self.assertTrue((project / ".copier-answers.yml").exists(), copy_output)
            (project / "user-notes.txt").write_text("Keep this user-owned file.\n")
            self.run_command("git", "init", str(project))
            self.run_command("git", "-C", str(project), "config", "user.name", "Test User")
            self.run_command(
                "git", "-C", str(project), "config", "user.email", "test@example.invalid"
            )
            self.run_command("git", "-C", str(project), "add", ".")
            self.run_command("git", "-C", str(project), "commit", "-m", "rendered project")

            readme_template.write_text("Generated from the updated template.\n")
            self.run_command("git", "-C", str(template), "add", ".")
            self.run_command("git", "-C", str(template), "commit", "-m", "update template")
            self.run_command("git", "-C", str(template), "tag", "v2.0.0")
            answers_before_update = (project / ".copier-answers.yml").read_text()
            self.assertIn(f"_src_path: {template}", answers_before_update)
            self.assertIn("_commit:", answers_before_update, answers_before_update)

            self.run_command(
                "copier",
                "update",
                "--defaults",
                "--trust",
                "--answers-file",
                ".copier-answers.yml",
                "--vcs-ref",
                "v2.0.0",
                str(project),
            )

            self.assertEqual(
                (project / "README.md").read_text(), "Generated from the updated template.\n"
            )
            self.assertEqual(
                (project / "user-notes.txt").read_text(), "Keep this user-owned file.\n"
            )
            answers = (project / ".copier-answers.yml").read_text()
            self.assertIn(f"_src_path: {template}", answers)
            self.assertIn("_commit: v2.0.0", answers)

    def test_update_leaves_project_owned_files_alone(self) -> None:
        owned = ("README.md", ".gitignore", ".suppressions-allow")
        with tempfile.TemporaryDirectory() as temporary_directory:
            template = Path(temporary_directory) / "template"
            project = Path(temporary_directory) / "project"
            template.mkdir()
            shutil.copy(ROOT / "copier.yml", template)
            shutil.copytree(ROOT / "template", template / "template")

            def commit(repository: Path, message: str) -> None:
                git = ("git", "-C", str(repository))
                identity = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid")
                self.run_command(*git, "add", "-A")
                self.run_command(*git, *identity, "commit", "-m", message)

            self.run_command("git", "init", str(template))
            commit(template, "initial template")
            self.run_command("git", "-C", str(template), "tag", "v1.0.0")
            self.run_command(
                "copier", "copy", "--defaults", "--data", "project_type=generic",
                "--vcs-ref", "v1.0.0", str(template), str(project),
            )
            for name in owned:
                (project / name).write_text("owned by the project\n")
            self.run_command("git", "init", str(project))
            commit(project, "project")

            for name in (*owned, "AGENTS.md"):
                with (template / "template" / f"{name}.jinja").open("a") as file:
                    file.write("\nfrom the new template\n")
            commit(template, "update template")
            self.run_command("git", "-C", str(template), "tag", "v2.0.0")
            self.run_command(
                "copier", "update", "--defaults", "--vcs-ref", "v2.0.0", cwd=project
            )

            for name in owned:
                self.assertEqual((project / name).read_text(), "owned by the project\n")
            self.assertIn("from the new template", (project / "AGENTS.md").read_text())


if __name__ == "__main__":
    unittest.main()
