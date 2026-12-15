"""Focused tests for the cross-platform launcher helpers."""

import tempfile
import unittest
from pathlib import Path

from run import check_python_version, requirements_fingerprint, venv_python_path


class LauncherTests(unittest.TestCase):
    def test_requires_python_310_or_newer(self):
        check_python_version(3, 10)
        check_python_version(3, 12)
        with self.assertRaisesRegex(RuntimeError, r"Python 3\.10\+"):
            check_python_version(3, 9)

    def test_uses_platform_specific_venv_python_path(self):
        project = Path("sample-project")
        self.assertEqual(
            venv_python_path(project, "Windows"),
            project / ".venv" / "Scripts" / "python.exe",
        )
        self.assertEqual(
            venv_python_path(project, "Darwin"),
            project / ".venv" / "bin" / "python",
        )
        self.assertEqual(
            venv_python_path(project, "Linux"),
            project / ".venv" / "bin" / "python",
        )

    def test_requirements_fingerprint_changes_with_file_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            requirements = Path(directory) / "requirements.txt"
            requirements.write_text("streamlit>=1.50\n", encoding="utf-8")
            first = requirements_fingerprint(requirements)
            requirements.write_text("streamlit>=1.51\n", encoding="utf-8")
            second = requirements_fingerprint(requirements)
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()