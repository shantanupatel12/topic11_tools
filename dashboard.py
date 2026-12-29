"""Topic 11 interactive dashboard for safe function-calling demonstrations."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from html import escape
from urllib.parse import parse_qs
import json
import os

from src.demo import make_runner

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Topic 11 | Tooling Lab</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif;color:#e8edf7;background:#0b1020}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 15% 0%,#1a2b50 0,transparent 38%),#0b1020;min-height:100vh}
.wrap{max-width:1120px;margin:auto;padding:34px 22px 60px}.top{display:flex;justify-content:space-between;align-items:center;gap:18px;margin-bottom:30px}
.brand{display:flex;align-items:center;gap:12px}.logo{width:44px;height:44px;border-radius:14px;background:linear-gradient(135deg,#6d8cff,#9d74f5);display:grid;place-items:center;font-size:22px;font-weight:800}
.eyebrow{color:#9eafff;font-size:12px;letter-spacing:.14em;text-transform:uppercase;font-weight:700}
h1{font-size:clamp(28px,4vw,42px);margin:8px 0 8px;letter-spacing:-.04em}.sub{color:#aab5ca;margin:0;line-height:1.6}
.badge{border:1px solid #3b527a;color:#b8d4ff;background:#172641;padding:8px 12px;border-radius:99px;font-size:12px;white-space:nowrap}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:26px 0}
.card{background:linear-gradient(145deg,#17233a,#111a2d);border:1px solid #293a58;border-radius:18px;padding:20px;box-shadow:0 14px 36px #0002}
.metric{font-size:26px;font-weight:750;margin:8px 0 3px}.muted{color:#9eabc1;font-size:13px;line-height:1.55}
.section{display:grid;grid-template-columns:1.15fr .85fr;gap:16px}.card h2{font-size:18px;margin:0 0 8px}
label{display:block;color:#cbd5e7;font-size:13px;margin:18px 0 8px}
input{width:100%;background:#0b1426;color:#f4f7ff;border:1px solid #405273;border-radius:10px;padding:13px 14px;font-size:16px;outline:none}
input:focus{border-color:#8da5ff;box-shadow:0 0 0 3px #8198ff25}
button{margin-top:14px;background:linear-gradient(100deg,#6687ff,#9875f5);color:white;border:0;border-radius:10px;padding:12px 17px;font-weight:700;font-size:14px;cursor:pointer}
button:hover{filter:brightness(1.1)}.tool{display:flex;gap:12px;padding:13px 0;border-bottom:1px solid #293750}.tool:last-child{border:0}
.dot{width:9px;height:9px;border-radius:50%;background:#68d6b2;margin-top:6px;flex:none}
.notice{margin-top:16px;padding:14px;border-radius:12px;background:#102b2a;border:1px solid #23645b;color:#b8f1df;font-size:13px}
.result{margin-top:18px;white-space:pre-wrap;overflow-wrap:anywhere;background:#08101e;border:1px solid #334766;padding:16px;border-radius:12px;color:#c9e7d9;font:13px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace}
.footer{margin-top:24px;color:#7888a3;font-size:12px}
@media(max-width:760px){.grid{grid-template-columns:1fr}.section{grid-template-columns:1fr}.top{align-items:flex-start;flex-direction:column}}
</style></head>
<body><main class="wrap">
<header class="top"><div class="brand"><div class="logo">T</div><div><div class="eyebrow">Pro Code Cohort · Topic 11</div><strong>Tooling Lab</strong></div></div><div class="badge">● Demo environment · Dry-run mode</div></header>
<div><h1>Function Calling &amp; Advanced Tools</h1><p class="sub">Explore guarded tool execution, approval checks, rate limits and safe previews in one interactive workspace.</p></div>
<div class="grid">
<div class="card"><div class="muted">Execution mode</div><div class="metric">Dry run</div><div class="muted">No real-world action is performed</div></div>
<div class="card"><div class="muted">Safety controls</div><div class="metric">4 layers</div><div class="muted">Validation · throttling · approval · idempotency</div></div>
<div class="card"><div class="muted">Tool action</div><div class="metric">Refund preview</div><div class="muted">Synthetic order ORD-1001</div></div>
</div>
<div class="section">
<section class="card"><h2>Run a safe tool preview</h2><p class="muted">Enter a refund amount to preview the tool call. The runner stays in dry-run mode and will not issue a refund.</p>
<form method="POST" action="/preview-refund"><label for="amount">Refund amount</label><input id="amount" name="amount" type="number" min="1" max="100000" step="1" value="300" required><button type="submit">Preview tool call →</button></form>
<div class="notice">✓ Safe mode enabled — this is a synthetic demonstration, not a payment system.</div>
{result}
</section>
<aside class="card"><h2>Tool safety pipeline</h2>
<div class="tool"><span class="dot"></span><div><strong>Schema validation</strong><div class="muted">Rejects missing or incorrectly typed arguments.</div></div></div>
<div class="tool"><span class="dot"></span><div><strong>Rate limiting</strong><div class="muted">Token bucket limits repeated tool calls.</div></div></div>
<div class="tool"><span class="dot"></span><div><strong>Approval gate</strong><div class="muted">Side-effect tools require approval outside dry-run mode.</div></div></div>
<div class="tool"><span class="dot"></span><div><strong>Idempotency</strong><div class="muted">Prevents duplicate side-effect execution.</div></div></div>
</aside></div>
<div class="footer">Topic 11 · Function calling and advanced tools · Synthetic data only</div>
</main></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def respond(self, html, status=200):
        data = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.respond(PAGE.format(result=""))

    def do_POST(self):
        if self.path != "/preview-refund":
            self.respond("Not found", 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            form = parse_qs(self.rfile.read(length).decode("utf-8"))
            amount = int(form.get("amount", ["300"])[0])
            if amount < 1 or amount > 100000:
                raise ValueError("Enter an amount between 1 and 100000.")
            result = make_runner(dry_run=True).invoke(
                "refund", {"order_id": "ORD-1001", "amount": amount}
            )
            output = escape(json.dumps(result, indent=2, default=str))
            result_html = '<div class="result"><strong>Tool response</strong>\\n' + output + '</div>'
            self.respond(PAGE.format(result=result_html))
        except (ValueError, KeyError) as exc:
            msg = escape(str(exc))
            self.respond(PAGE.format(result=f'<div class="notice">{msg}</div>'), 400)
        except Exception as exc:
            msg = escape(str(exc))
            self.respond(PAGE.format(result=f'<div class="notice">Demo error: {msg}</div>'), 500)

    def log_message(self, fmt, *args):
        print(fmt % args)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
