"""Normal and refusal regressions for manual workflows and required Git hooks."""

import importlib.util
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "local_verify", pathlib.Path(__file__).with_name("local_verify.py")
)
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)
REAL_CHECK_OUTPUT = subprocess.check_output
REAL_ROOT = GATE.ROOT


class LocalPolicyTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        shutil.copytree(GATE.ROOT / ".github", self.root / ".github")
        self.root_patch = patch.object(GATE, "ROOT", self.root)
        self.root_patch.start()
        self.config = patch.object(GATE.subprocess, "check_output", side_effect=self.hook)
        self.config.start()

    def tearDown(self):
        self.config.stop()
        self.root_patch.stop()
        self.temp.cleanup()

    @staticmethod
    def hook(args, **kwargs):
        name = args[-1]
        return (
            GATE.COMMAND if name.endswith(".command") else name.split("g7mb-")[1].split(".")[0]
        ) + "\n"

    def test_manual_only_and_installed_hooks_pass(self):
        GATE.policy()

    def test_automatic_trigger_is_rejected(self):
        path = self.root / ".github/workflows/nightly.yml"
        original = path.read_text()
        for event in ("push", "pull_request", "schedule", "workflow_run"):
            with self.subTest(event=event):
                path.write_text(
                    original.replace("  workflow_dispatch:", f"  {event}:\n  workflow_dispatch:")
                )
                with self.assertRaises(RuntimeError):
                    GATE.policy()

    def test_duplicate_event_and_new_yaml_are_rejected(self):
        path = self.root / ".github/workflows/nightly.yml"
        original = path.read_text()
        path.write_text(original + "\non:\n  push:\n")
        with self.assertRaises(RuntimeError):
            GATE.policy()
        path.write_text(original)
        path.with_suffix(".yaml").write_text("on: [push]\n")
        with self.assertRaises(RuntimeError):
            GATE.policy()

    def test_missing_hook_is_rejected(self):
        with (
            patch.object(GATE.subprocess, "check_output", return_value=""),
            self.assertRaises(RuntimeError),
        ):
            GATE.policy()

    def test_real_git_hook_configuration_and_missing_event(self):
        environment = {
            key: value for key, value in os.environ.items() if not key.startswith("GIT_")
        }
        snapshot_command = ["git", "-C", str(REAL_ROOT), "config", "--local", "--list"]
        before = REAL_CHECK_OUTPUT(snapshot_command, env=environment)
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True, env=environment)
        for event in ("pre-commit", "pre-push"):
            for field, value in (("event", event), ("command", GATE.COMMAND)):
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(self.root),
                        "config",
                        "--local",
                        f"hook.g7mb-{event}.{field}",
                        value,
                    ],
                    check=True,
                    env=environment,
                )

        def isolated_output(*args, **kwargs):
            return REAL_CHECK_OUTPUT(*args, **kwargs, env=environment)

        with patch.object(GATE.subprocess, "check_output", side_effect=isolated_output):
            GATE.policy()
            subprocess.run(
                [
                    "git",
                    "-C",
                    str(self.root),
                    "config",
                    "--local",
                    "--unset",
                    "hook.g7mb-pre-push.event",
                ],
                check=True,
                env=environment,
            )
            with self.assertRaises(subprocess.CalledProcessError):
                GATE.policy()
        after = REAL_CHECK_OUTPUT(snapshot_command, env=environment)
        self.assertTrue(before == after, "fixture changed the real repository configuration")

    def test_missing_release_tag_validation_is_rejected(self):
        path = self.root / ".github/workflows/server-release.yml"
        path.write_text(path.read_text().replace("--verify-tag", ""))
        with self.assertRaises(RuntimeError):
            GATE.policy()
