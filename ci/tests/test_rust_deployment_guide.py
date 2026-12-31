"""Keep the published Rust container example safe to copy."""

from pathlib import Path
import shlex
import unittest


GUIDE = (Path(__file__).resolve().parents[2] / "docs/products/emulebb-rust"
         / "reference/GUIDE-DOWNLOADS-PLATFORMS.md")


class RustDeploymentGuideTests(unittest.TestCase):
    def test_docker_run_keeps_management_local_and_publishes_peer_ports(self):
        lines = GUIDE.read_text(encoding="utf-8").replace("\\\n", " ").splitlines()
        commands = [shlex.split(line) for line in lines if line.startswith("docker run ")]
        self.assertTrue(commands, "missing Docker quick start")
        for command in commands:
            with self.subTest(command=command):
                ports = []
                for index, token in enumerate(command):
                    if token in {"-p", "--publish"}:
                        ports.append(command[index + 1])
                    elif token.startswith("--publish="):
                        ports.append(token.removeprefix("--publish="))
                self.assertCountEqual(ports, [
                    "127.0.0.1:20017:20017/tcp", "20019:20019/tcp", "20020:20020/udp",
                ])
                self.assertFalse({"-P", "--publish-all", "--network=host"} & set(command))
