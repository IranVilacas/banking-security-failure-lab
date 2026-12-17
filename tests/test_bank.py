import unittest
from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor
from src.bank import *
class T(unittest.TestCase):
 def setUp(self):
  self.b=Bank(); self.b.create_account('a','iran','100'); self.b.create_account('c','loja','0')
 def test_transfer(self):
  self.b.transfer('a','c','iran','40','k1'); self.assertEqual(self.b.accounts['a'].balance,Decimal('60.00'))
 def test_idempotent(self):
  self.b.transfer('a','c','iran','40','k1'); self.b.transfer('a','c','iran','40','k1')
  self.assertEqual(self.b.accounts['c'].balance,Decimal('40.00'))
 def test_insufficient_and_negative(self):
  with self.assertRaises(InsufficientFunds): self.b.transfer('a','c','iran','999','k2')
  with self.assertRaises(BankError): self.b.transfer('a','c','iran','-5','k3')
 def test_idor(self):
  with self.assertRaises(Unauthorized): self.b.transfer('a','c','outro','10','k4')
 def test_pin_lock(self):
  now=[0]; b=Bank(clock=lambda:now[0]); b.create_account('x','iran','10',pin='9999')
  for _ in range(3): self.assertFalse(b.verify_pin('x','0000'))
  with self.assertRaises(AccountLocked): b.verify_pin('x','9999')
 def test_race_no_double_spend(self):
  def pay(i):
   try: self.b.transfer('a','c','iran','60',f'r{i}'); return True
   except InsufficientFunds: return False
  with ThreadPoolExecutor(10) as e: results=list(e.map(pay,range(10)))
  self.assertEqual(sum(results),1); self.assertGreaterEqual(self.b.accounts['a'].balance,0)
 def test_audit_chain(self):
  self.b.transfer('a','c','iran','10','k9'); self.assertTrue(self.b.verify_audit())
  self.b.audit[0]['event']='adulterado'; self.assertFalse(self.b.verify_audit())
if __name__=='__main__': unittest.main()
