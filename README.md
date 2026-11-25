# LLM JSON Contract

[Português](README.pt-BR.md) · [Contributing](CONTRIBUTING.md)

Run a repeatable contract check on saved LLM responses before you pass them to application code. Validate strict JSON and a local JSON Schema Draft 2020-12 with one command. Reports include physical line numbers and a validation category without copying response text.

## Run the example

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
llm-json-contract examples/schema.json examples/responses.jsonl
```

The synthetic fixture contains one valid response, a missing field, and a Markdown-fenced response. Expect exit `1` with two findings. Use exit `0` for a fully valid batch and `2` for an invalid schema, a malformed JSONL envelope, or an unresolved reference.

Each nonblank UTF-8 line is a JSON object with exactly one string field named `response`. Put the model's exact decoded response string there. The CLI rejects code fences, duplicate object keys, and nonfinite numeric values. Use a self-contained schema with local `$defs` or fragments. References use an offline registry. JSON Schema `format` is an annotation in this tool. The check covers structural constraints and leaves claim verification to the caller. [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12)

Python 3.11 or newer is required. Installation uses the package registry. Validation runs locally.
