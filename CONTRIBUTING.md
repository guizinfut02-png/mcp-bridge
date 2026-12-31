# Como contribuir

Obrigado por ajudar a melhorar o MCP Bridge. Mudanças pequenas, testadas e bem explicadas são mais fáceis de revisar.

## Antes de abrir uma contribuição

1. Abra uma issue para descrever o problema ou a ideia.
2. Para novos conectores, indique a API oficial, os escopos necessários e quais dados serão lidos ou alterados.
3. Não envie tokens, senhas, capturas de tela com dados pessoais nem exemplos copiados de contas reais.
4. Prefira leitura e permissões mínimas. A versão atual não deve ganhar ações de escrita sem discussão e revisão específica.

## Desenvolvimento local

```bash
python -m venv .venv
# Ative o ambiente virtual no seu sistema.
python -m pip install -e ".[dev]"
pytest -q
ruff check .
ruff format --check .
```

## Pull requests

Inclua testes para novos comportamentos, atualize o README ou os documentos correspondentes e descreva qualquer mudança de escopo OAuth. Nunca comite `.env`, tokens de API ou credenciais. A CI roda em Python 3.11, 3.12 e 3.13.
