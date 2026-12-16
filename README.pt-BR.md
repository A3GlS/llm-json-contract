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

## Validar uma lista aninhada com uma referência local

```sh
llm-json-contract examples/nested/schema.json examples/nested/responses.jsonl
```

O schema usa `#/$defs/questao` para validar cada objeto de `questoes` sem buscar outro arquivo. As duas respostas sintéticas são JSON válido. Na linha 2, falta o campo `pontos` na segunda questão. O relatório mostra `records: 2`, `valid: 1` e uma falha `schema_violation` na linha 2 com a palavra-chave `required` (retorno `1`).
