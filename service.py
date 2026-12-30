"""Minimal inventory service for contract testing."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class InventoryServer(ThreadingHTTPServer):
    def __init__(self, address):
        super().__init__(address, Handler)
        self.items = {}
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def reply(self, code, obj):
        payload=json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(payload))); self.end_headers(); self.wfile.write(payload)
    def do_GET(self):
        if self.path == "/items": return self.reply(200,list(self.server.items.values()))
        sku=self.path.removeprefix("/items/")
        if self.path.startswith("/items/") and sku in self.server.items:
            return self.reply(200,self.server.items[sku])
        self.reply(404,{"error":"Not found"})
    def do_POST(self):
        if self.path != "/items": return self.reply(404,{"error":"Not found"})
        try: item=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))))
        except (ValueError,TypeError): return self.reply(400,{"error":"Invalid JSON"})
        if not isinstance(item,dict): return self.reply(400,{"error":"Invalid item"})
        sku,quantity=item.get("sku"),item.get("quantity")
        if not isinstance(sku,str) or not sku.isalnum() or type(quantity) is not int or quantity<0:
            return self.reply(400,{"error":"Invalid item"})
        if sku in self.server.items: return self.reply(409,{"error":"Duplicate SKU"})
        self.server.items[sku]={"sku":sku,"quantity":quantity}
        self.reply(201,self.server.items[sku])
    def do_DELETE(self):
        sku=self.path.removeprefix("/items/")
        if not self.path.startswith("/items/") or sku not in self.server.items: return self.reply(404,{"error":"Not found"})
        self.server.items.pop(sku)
        self.reply(200,{"deleted":sku})
if __name__=="__main__": InventoryServer(("127.0.0.1",8000)).serve_forever()
