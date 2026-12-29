# Създадено и сглобено от Георги Пенчев върху основата на софтуер с отворен код / Created and assembled by Georgi Penchev using open-source components
import json
import subprocess
import unittest
from unittest.mock import patch

import tishina_guard as guard


def fixture():
    return {
        "firewall": [
            {"name": "Domain", "enabled": True},
            {"name": "Private", "enabled": True},
            {"name": "Public", "enabled": True},
        ],
        "connections": [],
        "neighbors": [],
        "gateways": [],
        "startup": [],
    }


def collect_with(values):
    with patch.object(guard, "run_query", side_effect=lambda script: values[next(k for k, v in guard.COMMANDS.items() if v == script)]):
        return guard.collect()


class InventoryTests(unittest.TestCase):
    def test_scoring_and_external_filter(self):
        values = fixture()
        values["firewall"][2]["enabled"] = False
        values["connections"] = [
            {"state": "Listen", "localAddress": "0.0.0.0", "localPort": 445},
            {"state": "Listen", "localAddress": "::", "localPort": 445},
            {"state": "Listen", "localAddress": "::", "localPort": 3389},
            {"state": "Listen", "localAddress": "::1", "localPort": 23},
            {"state": "Established", "remoteAddress": "8.8.8.8"},
            {"state": "Established", "remoteAddress": "192.168.1.1"},
            {"state": "Established", "remoteAddress": "::ffff:8.8.8.8"},
        ]
        result = collect_with(values)
        self.assertEqual(result["score"], 60)
        self.assertEqual(result["sensitivePorts"], [445, 3389])
        self.assertEqual(len(result["listeners"]), 4)
        self.assertEqual(len(result["external"]), 2)

    def test_penalty_is_capped(self):
        values = fixture()
        values["connections"] = [
            {"state": "Listen", "localAddress": "0.0.0.0", "localPort": port}
            for port in guard.SENSITIVE_PORTS
        ]
        self.assertEqual(collect_with(values)["score"], 70)

    def test_incomplete_profile_and_query_errors_withhold_score(self):
        values = fixture()
        values["firewall"].pop()
        result = collect_with(values)
        self.assertIsNone(result["score"])
        self.assertIn("firewall", result["errors"])

        def query(script):
            if script == guard.COMMANDS["startup"]:
                raise subprocess.TimeoutExpired("powershell", 60)
            return fixture()[next(k for k, v in guard.COMMANDS.items() if v == script)]

        with patch.object(guard, "run_query", side_effect=query):
            result = guard.collect()
        self.assertIsNone(result["score"])
        self.assertIn("startup", result["errors"])
        self.assertEqual(result["firewall"], fixture()["firewall"])

    def test_addresses(self):
        for address in ("127.0.0.1", "192.168.1.1", "::1", "ff02::1", "invalid", None):
            with self.subTest(address=address):
                self.assertFalse(guard.is_external(address))
        self.assertTrue(guard.is_external("2606:4700:4700::1111"))

    def test_report_escapes_script_termination(self):
        result = collect_with(fixture())
        result["startup"] = [{"name": "</script><script>alert(1)</script>"}]
        page = guard.render_report(result).decode("utf-8")
        self.assertNotIn("</script><script>alert(1)</script>", page)
        self.assertIn(r"\u003c/script>", page)
        encoded = page.split("const data = ", 1)[1].split(";\n", 1)[0]
        self.assertEqual(json.loads(encoded)["startup"][0]["name"], "</script><script>alert(1)</script>")

    @patch("tishina_guard.subprocess.run")
    def test_query_errors_are_reported(self, run):
        run.return_value = subprocess.CompletedProcess([], 1, "", "access denied")
        with self.assertRaisesRegex(RuntimeError, "access denied"):
            guard.run_query("test")
        run.return_value = subprocess.CompletedProcess([], 0, "not json", "")
        with self.assertRaisesRegex(RuntimeError, "Invalid PowerShell JSON"):
            guard.run_query("test")
        run.return_value = subprocess.CompletedProcess([], 0, "{}", "")
        with self.assertRaisesRegex(RuntimeError, "unexpected result"):
            guard.run_query("test")


if __name__ == "__main__":
    unittest.main()
