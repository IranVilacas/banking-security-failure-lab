# Falhas e correções

1. **Double-spend:** duas transferências simultâneas liam o mesmo saldo. Correção: lock + operação atômica.
2. **Duplicidade:** retry de rede debitava de novo. Correção: idempotência.
3. **IDOR:** trocar o ID da conta acessava outro usuário. Correção: checar proprietário no servidor.
4. **Força bruta de PIN:** sem limite. Correção: bloqueio após 3 falhas.
5. **Auditoria adulterável:** correção com hash encadeado.

Tudo simulado, para estudo defensivo.
