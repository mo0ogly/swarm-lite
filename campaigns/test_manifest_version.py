"""The version written in a manifest is the client's, not a message of the wrapper that starts it. No model."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manifest  # noqa: E402


def said(*lines, code=0):
    return manifest.version(sys.executable, "-I", "-c", f"import sys; print({chr(10).join(lines)!r}); sys.exit({code})")


class Version(unittest.TestCase):
    def test_a_start_up_message_is_not_the_version(self):
        self.assertEqual(said("Starting the proxy...", "Listening on 127.0.0.1:4000", "2.1.354 (Claude Code)"), "2.1.354 (Claude Code)")

    def test_an_address_at_the_start_of_a_line_is_not_a_version(self):
        self.assertEqual(said("127.0.0.1 ready", "2.1.354 (Claude Code)"), "2.1.354 (Claude Code)")

    def test_usual_outputs_are_kept(self):
        for line in ("2.1.354 (Claude Code)", "Python 3.14.4", "2026.3.23", "fake 1"):
            self.assertEqual(said(line), line)

    def test_nothing_or_a_failure_gives_no_version(self):
        self.assertIsNone(said(""))
        self.assertIsNone(said("2.1.354 (Claude Code)", code=1))
        self.assertIsNone(manifest.version("no-such-client-here"))


if __name__ == "__main__":
    unittest.main()
