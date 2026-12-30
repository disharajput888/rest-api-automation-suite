import threading
import unittest
from playwright.sync_api import sync_playwright
from service import InventoryServer

class ContractTests(unittest.TestCase):
    def setUp(self):
        server=InventoryServer(("127.0.0.1",0))
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        self.addCleanup(server.server_close);self.addCleanup(thread.join,3);self.addCleanup(server.shutdown)
        pw=sync_playwright().start();self.addCleanup(pw.stop)
        self.api=pw.request.new_context(base_url=f"http://127.0.0.1:{server.server_port}")
        self.addCleanup(self.api.dispose)
    def seed(self):
        return self.api.post("/items",data={"sku":"BOOK1","quantity":3})
    def test_create_and_get(self):
        response=self.seed()
        self.assertEqual(response.status,201)
        self.assertIn("application/json",response.headers["content-type"])
        self.assertEqual(self.api.get("/items/BOOK1").json(),{"sku":"BOOK1","quantity":3})
    def test_duplicate(self):
        self.seed();self.assertEqual(self.seed().status,409)
    def test_invalid_quantities(self):
        for value in [-1,1.5,True,"three"]:
            with self.subTest(value=value):
                self.assertEqual(self.api.post("/items",data={"sku":"ITEM2","quantity":value}).status,400)
        self.assertEqual(self.api.get("/items").json(),[])
    def test_delete(self):
        self.seed();self.assertEqual(self.api.delete("/items/BOOK1").status,200)
        self.assertEqual(self.api.get("/items/BOOK1").status,404)
    def test_missing(self):
        self.assertEqual(self.api.get("/items/MISSING").status,404)
    def test_invalid_json(self):
        self.assertEqual(self.api.post("/items",data="not-json",headers={"content-type":"application/json"}).status,400)
if __name__=="__main__": unittest.main(verbosity=2)
