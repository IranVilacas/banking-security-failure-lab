from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from threading import RLock
import hashlib, time

class BankError(Exception): pass
class InsufficientFunds(BankError): pass
class Unauthorized(BankError): pass
class AccountLocked(BankError): pass

def money(v):
    try: d=Decimal(str(v))
    except InvalidOperation: raise BankError("valor inválido")
    if d<=0: raise BankError("valor deve ser positivo")
    return d.quantize(Decimal("0.01"))

@dataclass
class Account:
    id:str; owner:str; balance:Decimal=Decimal("0.00"); pin_hash:str=""
    failed:int=0; locked_until:float=0.0

class Bank:
    def __init__(self, clock=time.time):
        self.accounts={}; self.idempotency={}; self.audit=[]; self.lock=RLock(); self.clock=clock
    def _audit(self,event):
        prev=self.audit[-1]["hash"] if self.audit else "GENESIS"
        h=hashlib.sha256((prev+event).encode()).hexdigest()
        self.audit.append({"event":event,"prev":prev,"hash":h})
    def create_account(self,aid,owner,initial="0",pin="1234"):
        with self.lock:
            if aid in self.accounts: raise BankError("conta já existe")
            bal=Decimal(str(initial))
            if bal<0: raise BankError("saldo inicial inválido")
            acc=Account(aid,owner,bal,hashlib.sha256(pin.encode()).hexdigest())
            self.accounts[aid]=acc; self._audit(f"create:{aid}:{owner}"); return acc
    def _owned(self,aid,owner):
        acc=self.accounts.get(aid)
        if not acc: raise BankError("conta não encontrada")
        if acc.owner!=owner: raise Unauthorized("acesso negado à conta de outro usuário")
        return acc
    def verify_pin(self,aid,pin):
        with self.lock:
            acc=self.accounts[aid]
            if self.clock()<acc.locked_until: raise AccountLocked("conta bloqueada temporariamente")
            if hashlib.sha256(pin.encode()).hexdigest()!=acc.pin_hash:
                acc.failed+=1
                if acc.failed>=3: acc.locked_until=self.clock()+300; acc.failed=0
                self._audit(f"pin_fail:{aid}"); return False
            acc.failed=0; return True
    def transfer(self,src,dst,owner,amount,idempotency_key):
        amt=money(amount)
        with self.lock:  # débito+crédito atômicos: corrige corrida/double-spend
            if idempotency_key in self.idempotency:
                return self.idempotency[idempotency_key]  # retry seguro, sem duplicar
            a=self._owned(src,owner); b=self.accounts.get(dst)
            if not b: raise BankError("destino não encontrado")
            if a.balance<amt: raise InsufficientFunds("saldo insuficiente")
            a.balance-=amt; b.balance+=amt
            receipt={"from":src,"to":dst,"amount":str(amt),"key":idempotency_key}
            self.idempotency[idempotency_key]=receipt
            self._audit(f"transfer:{src}->{dst}:{amt}:{idempotency_key}")
            return receipt
    def verify_audit(self):
        prev="GENESIS"
        for e in self.audit:
            if e["prev"]!=prev: return False
            if e["hash"]!=hashlib.sha256((prev+e["event"]).encode()).hexdigest(): return False
            prev=e["hash"]
        return True
