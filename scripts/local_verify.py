"""Fail-closed local commit/push gate; never invokes remote Actions or releases."""

import os
import pathlib
import re
import subprocess
import sys
import venv

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMMAND = "python3 scripts/local_verify.py"
ENV = ROOT / ".venv"
os.environ["PATH"] = str(ENV / "bin") + os.pathsep + os.environ["PATH"]


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def policy():
    workflows = [p for p in (ROOT / ".github/workflows").iterdir() if p.suffix in (".yml", ".yaml")]
    if {p.name for p in workflows} != {
        "g7-module-release.yml",
        "server-release.yml",
        "nightly.yml",
        "performance.yml",
    }:
        raise RuntimeError("workflow inventory changed: review local policy")
    for path in workflows:
        text = path.read_text()
        top = re.findall(r"(?m)^([^\s#][^\n]*?):", text)
        if top.count("on") != 1 or set(top) - {"name", "on", "permissions", "env", "jobs"}:
            raise RuntimeError(f"ambiguous workflow keys: {path}")
        event = re.search(r"(?m)^on:\n((?:[ \t].*\n|\n)+)", text)
        if not event:
            raise RuntimeError(f"missing explicit event: {path}")
        events = re.findall(r"(?m)^  ([a-z_]+):", event[1])
        if events != ["workflow_dispatch"]:
            raise RuntimeError(f"automatic/unknown trigger rejected: {path}")
        if path.name.endswith("release.yml"):
            for required in (
                "inputs:",
                "required: true",
                "ref: ${{ inputs.tag }}",
                "git cat-file -t",
                "release-policy --tag",
                "--verify-tag",
            ):
                if required not in text:
                    raise RuntimeError(f"release validation missing: {required}")
    for event in ("pre-commit", "pre-push"):
        for key, expected in (("command", COMMAND), ("event", event)):
            actual = subprocess.check_output(
                ["git", "config", "--local", "--get", f"hook.g7mb-{event}.{key}"],
                cwd=ROOT,
                text=True,
            ).strip()
            if actual != expected:
                raise RuntimeError(f"missing/mismatched {event} hook {key}")


def main():
    if sys.argv[1:] == ["install"]:
        venv.EnvBuilder(with_pip=True).create(ENV)
        run(str(ENV / "bin/python"), "-m", "pip", "install", "-e", "./tools/harness[dev]")
        for event in ("pre-commit", "pre-push"):
            run("git", "config", "--local", f"hook.g7mb-{event}.event", event)
            run("git", "config", "--local", f"hook.g7mb-{event}.command", COMMAND)
        policy()
        return
    policy()
    run("git", "diff", "--quiet")
    run(
        str(ENV / "bin/ruff"),
        "check",
        "--config",
        "tools/harness/pyproject.toml",
        "scripts/local_verify.py",
        "scripts/test_local_verify.py",
        "scripts/test_macos_loader.py",
    )
    run("python3", "-m", "unittest", "discover", "-s", "scripts", "-p", "test_*.py")
    run("git", "diff", "--check")
    run("cargo", "xtask", "ci")
    policy()


if __name__ == "__main__":
    main()
