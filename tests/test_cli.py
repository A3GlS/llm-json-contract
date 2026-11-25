import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from llm_json_contract import main


class ContractTests(unittest.TestCase):
    def run_check(self, schema, *lines):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "schema.json").write_text(json.dumps(schema), encoding="utf-8")
            (root / "responses.jsonl").write_text("\n".join(lines), encoding="utf-8")
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                try:
                    status = main([str(root / "schema.json"), str(root / "responses.jsonl")])
                except SystemExit as error:
                    status = error.code
            return status, stdout.getvalue(), stderr.getvalue()

    def test_validates_local_reference_and_does_not_echo_model_text(self):
        schema = {"$defs": {"answer": {"type": "integer"}}, "$ref": "#/$defs/answer"}
        code, output, error = self.run_check(schema,
            json.dumps({"response": "13"}), json.dumps({"response": '"private-text"'}))
        self.assertEqual(code, 1, error)
        self.assertNotIn("private-text", output)
        self.assertEqual(json.loads(output)["failures"], [{"line": 2, "reason": "schema_violation", "keyword": "type"}])

    def test_strict_json_rejects_fences_duplicate_keys_and_nonfinite_numbers(self):
        records = [json.dumps({"response": value}) for value in ('```json\n{}\n```', '{"a":1,"a":2}', '1e999', 'NaN')]
        code, output, error = self.run_check(True, *records)
        self.assertEqual(code, 1, error)
        self.assertEqual([f["reason"] for f in json.loads(output)["failures"]], ["invalid_json"] * 4)

    def test_unavailable_schema_reference_fails_without_remote_resolution(self):
        code, output, error = self.run_check({"$ref": "https://example.invalid/schema"}, '{"response":"{}"}')
        self.assertEqual(code, 2)
        self.assertEqual(output, "")
        self.assertIn("unresolved schema reference", error)

    def test_invalid_record_and_empty_input_are_rejected(self):
        for lines in ((), ('{"response":42}',), ('{"response":"{}","prompt":"other"}',)):
            with self.subTest(lines=lines):
                self.assertEqual(self.run_check(True, *lines)[0], 2)

    def test_valid_records_pass(self):
        code, output, error = self.run_check({"type": "object"}, '{"response":"{}"}')
        self.assertEqual(code, 0, error)
        self.assertEqual(json.loads(output), {"records": 1, "valid": 1, "failures": []})
