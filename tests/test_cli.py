import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from promptdiff.cli import main


class CliTest(unittest.TestCase):
    def _write(self, root: str, name: str, text: str) -> Path:
        path = Path(root) / name
        path.write_text(text, encoding='utf-8')
        return path

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as root:
            old = self._write(root, 'v1.md', '- Must keep JSON output\n- Avoid logs\n')
            new = self._write(root, 'v2.md', '- Keep JSON output\n- Avoid logs\n')
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(old), str(new), '--json'])
            payload = json.loads(out.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(payload['summary']['removed_constraints'], 0)
        self.assertEqual(payload['summary']['removed'], 1)

    def test_fail_on_removed(self):
        with tempfile.TemporaryDirectory() as root:
            old = self._write(root, 'v1.md', 'Never log secrets\n')
            new = self._write(root, 'v2.md', 'Log requests\n')
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(old), str(new), '--fail-on-removed'])
        self.assertEqual(code, 3)
        self.assertIn('removed constraint', out.getvalue())

    def test_missing_file_returns_two(self):
        with tempfile.TemporaryDirectory() as root:
            missing = Path(root) / 'missing.md'
            err = io.StringIO()
            with redirect_stderr(err):
                code = main([str(missing), str(missing)])
        self.assertEqual(code, 2)
        self.assertIn('promptdiff:', err.getvalue())
