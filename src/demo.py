from src.bank import Bank
b=Bank(); b.create_account('a1','iran','100'); b.create_account('a2','loja','0')
print(b.transfer('a1','a2','iran','30','tx-1'))
print('retry idempotente:',b.transfer('a1','a2','iran','30','tx-1'))
print('saldos',b.accounts['a1'].balance,b.accounts['a2'].balance,'auditoria ok',b.verify_audit())
if __name__=='__main__': pass
