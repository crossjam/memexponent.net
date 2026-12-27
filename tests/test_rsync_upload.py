import os
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

TASKS = Path(__file__).parents[1] / "poe_tasks.toml"


@unittest.skipUnless(shutil.which("rsync"), "rsync is required")
class TestRsyncUpload(unittest.TestCase):
    def test_ssh_key_is_passed_as_one_argument(self):
        task = tomllib.loads(TASKS.read_text())["tool"]["poe"]["tasks"]["rsync_upload"]
        shell = task["sequence"][-1]["shell"]

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "_site_production").mkdir()
            ssh = root / "ssh"
            ssh.write_text('#!/bin/sh\nprintf "%s\\0" "$@" > "$SSH_ARGS"\nexit 1\n')
            ssh.chmod(0o755)
            args_file = root / "ssh-args"
            defaults = {arg["name"]: arg["default"] for arg in task["args"]}
            env = (
                os.environ
                | defaults
                | {
                    "PATH": f"{root}{os.pathsep}{os.environ['PATH']}",
                    "SSH_ARGS": str(args_file),
                }
            )

            for key in ("", "/tmp/key", "/tmp/deploy keys/id", "/tmp/a'b\"c\\d", "/tmp/a''b\n"):
                with self.subTest(key=key):
                    args_file.unlink(missing_ok=True)
                    subprocess.run(
                        ["sh", "-c", shell],
                        cwd=root,
                        env=env | {"SSH_KEY": key},
                        capture_output=True,
                        check=False,
                    )
                    args = args_file.read_bytes().split(b"\0")[:-1]
                    expected = [b"-p", b"22"]
                    if key:
                        expected += [b"-i", os.fsencode(key)]
                    self.assertEqual(
                        args[: len(expected) + 3],
                        expected + [b"-l", b"exedev", b"pirateninja-websites.exe.xyz"],
                    )
