"""Check saved model responses against a local JSON Schema Draft 2020-12."""

import argparse
import json
from math import isfinite
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from referencing import Registry
from referencing.exceptions import Unresolvable


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def reject_constant(_):
    raise ValueError("nonfinite number in JSON")


def finite_float(value):
    number = float(value)
    if not isfinite(number):
        reject_constant(value)
    return number


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_object, parse_constant=reject_constant, parse_float=finite_float)


def load_validator(path):
    try:
        schema = parse_json(path.read_text(encoding="utf-8-sig"))
        if isinstance(schema, dict) and "$schema" in schema:
            if schema["$schema"] not in ("https://json-schema.org/draft/2020-12/schema", "https://json-schema.org/draft/2020-12/schema#"):
                raise ValueError("unsupported schema dialect")
        Draft202012Validator.check_schema(schema)
    except (SchemaError, ValueError, RecursionError) as error:
        raise ValueError("invalid schema; expected JSON Schema Draft 2020-12") from error
    return Draft202012Validator(schema, registry=Registry())


def check_responses(stream, validator):
    failures = []
    records = 0
    for line_number, line in enumerate(stream, 1):
        if not line.strip():
            continue
        try:
            row = parse_json(line)
        except (ValueError, RecursionError) as error:
            raise ValueError(f"line {line_number}: malformed JSONL record") from error
        if not isinstance(row, dict) or row.keys() != {"response"} or not isinstance(row["response"], str):
            raise ValueError(f"line {line_number}: expected exactly one string field named response")
        records += 1
        try:
            response = parse_json(row["response"])
        except (ValueError, RecursionError):
            failures.append({"line": line_number, "reason": "invalid_json"})
            continue
        try:
            failure = next(validator.iter_errors(response), None)
        except Unresolvable as error:
            raise ValueError(f"line {line_number}: unresolved schema reference; use a self-contained schema") from error
        if failure is not None:
            failures.append({"line": line_number, "reason": "schema_violation", "keyword": failure.validator})
    if not records:
        raise ValueError("expected at least one JSONL record")
    return {"records": records, "valid": records - len(failures), "failures": failures}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", type=Path)
    parser.add_argument("responses", type=Path, help="JSON Lines file with a string response field")
    args = parser.parse_args(argv)
    try:
        validator = load_validator(args.schema)
        with args.responses.open(encoding="utf-8-sig") as stream:
            report = check_responses(stream, validator)
    except OSError:
        parser.error("could not read schema or response file")
    except UnicodeError:
        parser.error("expected UTF-8 files")
    except ValueError as error:
        parser.error(str(error))
    except RecursionError:
        parser.error("schema validation exceeded the maximum nesting depth")
    print(json.dumps(report, indent=2))
    return int(bool(report["failures"]))


if __name__ == "__main__":
    raise SystemExit(main())
