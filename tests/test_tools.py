import unittest
from src.toolkit import Runner, Tool, ToolError, TokenBucket, idempotency_key
from src import shop
class ToolTests(unittest.TestCase):
    def runner(self,**kw):
        return Runner([Tool("find_order",shop.find_order,{"customer_id":str}),
                       Tool("refund",shop.refund,{"order_id":str,"amount":int},True,preview=shop.preview_refund)],
                      approve=lambda n,a:True,**kw)
    def test_contract(self): self.assertEqual(shop.find_order("C-101")["order_id"],"ORD-1001")
    def test_dry_run(self): self.assertIn("Would refund",self.runner(dry_run=True).invoke("refund",{"order_id":"ORD-1001","amount":100})["dry_run"])
    def test_approval(self):
        r=Runner([Tool("refund",shop.refund,{"order_id":str,"amount":int},True)],approve=lambda n,a:False)
        with self.assertRaises(ToolError): r.invoke("refund",{"order_id":"ORD-1001","amount":100})
    def test_unknown_tool(self):
        with self.assertRaises(ToolError): self.runner().invoke("missing",{})
    def test_invalid_arguments(self):
        with self.assertRaises(ToolError): self.runner().invoke("refund",{"order_id":"ORD-1001","amount":"100"})
    def test_rate_limit(self):
        b=TokenBucket(1,0.00001); self.assertTrue(b.take()); self.assertFalse(b.take())
    def test_idempotency(self): self.assertEqual(idempotency_key("r","t",{"a":1}),idempotency_key("r","t",{"a":1}))
if __name__=="__main__": unittest.main()
