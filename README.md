# Banking Security Failure Lab

Laboratório **defensivo e simulado** de falhas comuns em sistemas bancários e suas correções. Sem exploração, sem dados reais, sem conexão com bancos.

## Falhas demonstradas e corrigidas
| Falha | Correção |
|---|---|
| Gasto duplo / corrida (double-spend) | Lock por conta + débito atômico |
| Requisição duplicada (retry/webhook) | Chave de idempotência |
| Saldo insuficiente / valor negativo | Validação com `Decimal` |
| Acesso à conta de outro usuário (IDOR) | Autorização por proprietário |
| Tentativas repetidas de PIN | Bloqueio temporário (rate limit) |
| Falta de rastreabilidade | Auditoria append-only com hash encadeado |

## Como rodar
```bash
python -m unittest discover -s tests -v
python -m src.demo
```
## Estrutura
`src/bank.py` núcleo seguro · `src/demo.py` demonstração · `tests/` testes automatizados · `docs/falhas-e-correcoes.md`

> Projeto educacional de portfólio. Não é sistema bancário real.
