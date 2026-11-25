# LLM JSON Contract

[English](README.md) · [Como contribuir](CONTRIBUTING.md)

Valide respostas de modelos antes de consumi-las na aplicação. A ferramenta exige JSON estrito e usa um JSON Schema Draft 2020-12 local. O relatório mostra linhas e categorias de falha sem reproduzir respostas.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
llm-json-contract examples/schema.json examples/responses.jsonl
```

O exemplo inclui uma resposta válida e duas inválidas, com retorno `1`. O retorno `0` indica lote válido e `2` indica problema no schema, no arquivo de entrada ou em uma referência não resolvida.

Cada linha deve conter um objeto JSON com apenas o campo textual `response`. Preserve o texto exato que o modelo retornou. Use referências internas ao schema, como `#/$defs/Item`. Após a instalação em Python 3.11 ou posterior, a validação roda sem rede.
