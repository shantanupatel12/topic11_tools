"""Minimal local dashboard for the synthetic tool-calling demo."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from src.demo import make_runner

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body=b"""<!doctype html><html><head><title>Topic 11 Tool Dashboard</title></head><body><h1>Function Calling & Advanced Tools</h1><p>Synthetic demonstration only.</p><form method='POST'><label>Refund amount <input name='amount' type='number' value='300' min='1'></label><button>Preview refund</button></form><pre id='result'></pre></body></html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        from urllib.parse import parse_qs
        data=parse_qs(self.rfile.read(int(self.headers.get("Content-Length",0))).decode())
        amount=int(data.get("amount",["300"])[0])
        result=make_runner(dry_run=True).invoke("refund",{"order_id":"ORD-1001","amount":amount})
        body=("<html><body><h2>Dry-run preview</h2><pre>"+json.dumps(result,indent=2)+"</pre><a href='/'>Back</a></body></html>").encode()
        self.send_response(200)
        self.send_header("Content-Type","text/html")
        self.end_headers()
        self.wfile.write(body)

if __name__=="__main__":
    port=int(os.environ.get("PORT","8000"))
    HTTPServer(("0.0.0.0",port),Handler).serve_forever()
