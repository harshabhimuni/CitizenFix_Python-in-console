import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_cli(*lines):
    result = subprocess.run(
        [sys.executable, "main.py"],
        input="\n".join(lines) + "\n",
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=ROOT,
        timeout=30,
    )
    return result


class CitizenFixCliTest(unittest.TestCase):
    def test_exit(self):
        result = run_cli("4")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Goodbye", result.stdout)

    def test_report_issue_and_view(self):
        result = run_cli(
            "1", "1", "1", "Ring Road", "Urgent pothole near bus stop",
            "2", "3", "4",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ring Road", result.stdout)
        self.assertIn("Priority: High", result.stdout)

    def test_officer_updates_ticket(self):
        result = run_cli(
            "2", "officer@city.gov", "Officer@123",
            "2", "101", "3", "Pothole filled",
            "1", "4",
            "4", "4",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ticket #101 updated to 'Resolved'", result.stdout)
        self.assertIn("Officer Note: Pothole filled", result.stdout)

    def test_wrong_password_rejected(self):
        result = run_cli("2", "officer@city.gov", "wrong", "4")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Login Failed", result.stdout)

    def test_analytics(self):
        result = run_cli("3", "", "4")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Total Logged Complaints:  4", result.stdout)


if __name__ == "__main__":
    unittest.main()
