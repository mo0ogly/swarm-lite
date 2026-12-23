"""Every bench that starts a Claude Code-compatible client forbids the tools that reach outside its episode."""
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from client_tools import OUTSIDE_TOOLS  # noqa: E402

FOLDERS = ("cases", "guards", "h01", "invoice")  # probes/ talk to a local stand-in, never to a model


class ClientTools(unittest.TestCase):
    def test_every_bench_forbids_them(self):
        benches = [p for d in FOLDERS for p in sorted((HERE / d).glob("*.py")) if '"--strict-mcp-config"' in p.read_text(encoding="utf-8")]
        self.assertGreaterEqual(len(benches), 8)
        for path in benches:
            text = path.read_text(encoding="utf-8")
            with self.subTest(bench=path.name):
                self.assertIn("from client_tools import OUTSIDE_TOOLS", text)
                lists = re.findall(r'"--disallowedTools",([^\]]*?)"--', text)  # up to the next option of the command
                self.assertEqual(text.count('"--strict-mcp-config"'), len(lists))
                self.assertTrue(all("*OUTSIDE_TOOLS" in part for part in lists))

    def test_the_list_names_the_tool_that_was_used(self):
        self.assertTrue({"SendMessage", "ListAgents", "CronCreate", "ScheduleWakeup", "WebFetch"} <= set(OUTSIDE_TOOLS))


if __name__ == "__main__":
    unittest.main()
