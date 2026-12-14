# Automação de documentos com IA

Transforma documento em texto (boleto, nota fiscal, contrato, recibo) em
dados estruturados: tipo, valor, vencimento e CPF/CNPJ, com saída em CSV
pronta para planilha ou sistema.

## Por que assim

- **Extração determinística e auditável** para os campos críticos — valor e
  documento não podem depender de "achismo" de modelo.
- **Nunca inventa:** campo não encontrado volta vazio, para revisão humana.
- Um LLM pode entrar depois para documentos livres, sempre validando os
  campos críticos contra o texto original.

É o tipo de automação que uso para organizar finanças e processos:
documento entra, planilha sai preenchida.

## Como rodar

```bash
python automacao.py   # exemplo com boleto sintético
pytest                # testes
```

Somente biblioteca padrão do Python. Todos os dados de exemplo são fictícios.
