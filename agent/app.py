#!/usr/bin/env python3
"""Deadline Elf — personal agent for Fly Hack-mas.
Runs on a Sprite, uses GitHub Sprites connector (key never on Sprite).
Stdlib only. Local demo works without connector.
"""
import json, os, subprocess, urllib.request, urllib.parse, html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime, timezone

ROOT=Path(__file__).parent
DATA=ROOT/"data"/"items.json"
SEED=[
 {"name":"Fly Hack-mas","deadline":"2027-01-01T23:59:00-08:00","prize":2500,"cost":0,"status":"building"},
 {"name":"PARUS claim","deadline":"2026-12-29T20:31:00+07:00","prize":0,"cost":0,"status":"decide"},
 {"name":"LiquidityOS claim","deadline":"2027-01-07T23:59:00+07:00","prize":0,"cost":0,"status":"waiting"},
]

def load():
    if DATA.exists():
        try: return json.loads(DATA.read_text())
        except Exception: pass
    DATA.parent.mkdir(parents=True,exist_ok=True); DATA.write_text(json.dumps(SEED,indent=2)); return list(SEED)

def save(items): DATA.parent.mkdir(parents=True,exist_ok=True); DATA.write_text(json.dumps(items,indent=2))

def score(item):
    if item.get("cost",0)>0: return 5,"SKIP paid"
    p=item.get("prize",0)
    s=90 if p>=1000 else 70 if p>=100 else 50
    return s,("GAS" if s>=65 else "CHECK")

def connector():
    """Discover GitHub connector inside Sprite; return dict status."""
    override=os.environ.get("GITHUB_GATEWAY_BASE_URL")
    if override: return {"match":"connected","gateway_base_url":override.rstrip("/"),"source":"env"}
    for cmd in (["sprite-env","connectors","find","github"],["/.sprite/bin/sprite-env","connectors","find","github"]):
        try:
            out=subprocess.run(cmd,capture_output=True,text=True,timeout=10)
            if out.stdout.strip():
                d=json.loads(out.stdout); c=d.get("connector") or {}
                return {"match":d.get("match","none"),"gateway_base_url":(c.get("gateway_base_url") or "").rstrip("/"),"next_step":d.get("next_step",""),"source":"sprite-env"}
        except Exception: pass
    return {"match":"unavailable","gateway_base_url":"","next_step":"Run on a Sprite and connect GitHub connector in Fly dashboard.","source":"local"}

def scout():
    c=connector()
    if c["match"]!="connected" or not c["gateway_base_url"]:
        return {"connector":c,"results":[],"note":"Connector not connected yet; local agent still tracks deadlines."}
    q=urllib.parse.quote("hackathon prize agent created:>2026-12-20")
    url=f"{c['gateway_base_url']}/search/repositories?q={q}&sort=updated&per_page=10"
    req=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"deadline-elf"}) # NO Authorization: gateway injects credential
    with urllib.request.urlopen(req,timeout=20) as r: data=json.load(r)
    results=[{"name":x["full_name"],"url":x["html_url"],"stars":x["stargazers_count"],"desc":x.get("description") or ""} for x in data.get("items",[])]
    return {"connector":c,"results":results,"note":"Live via GitHub Sprites connector; key never entered Sprite."}

def page():
    items=sorted(load(),key=lambda x:x["deadline"]); c=connector(); now=datetime.now(timezone.utc)
    rows=""
    for i in items:
        s,v=score(i); rows+=f"<tr><td>{html.escape(i['name'])}</td><td>{html.escape(i['deadline'])}</td><td>${i.get('prize',0):,}</td><td>{v} ({s})</td><td>{html.escape(i.get('status',''))}</td></tr>"
    return f"""<!doctype html><title>Deadline Elf</title><style>body{{font-family:system-ui;background:#07130d;color:#eafff1;max-width:900px;margin:40px auto;padding:20px}}table{{width:100%;border-collapse:collapse}}td,th{{border-bottom:1px solid #285;padding:10px;text-align:left}}button{{background:#16c784;border:0;padding:12px 18px;border-radius:10px;font-weight:700}}pre{{white-space:pre-wrap;background:#0d2417;padding:15px;border-radius:12px}}</style>
<h1>🧝 Deadline Elf</h1><p>Personal agent living on a Fly Sprite. It remembers free opportunities, rejects paid-entry traps, and scouts GitHub through a Sprites connector — credential stays off the Sprite.</p>
<p><b>Connector:</b> {html.escape(c['match'])} {html.escape(c.get('next_step',''))}</p>
<table><tr><th>Quest</th><th>Deadline</th><th>Prize</th><th>Verdict</th><th>Status</th></tr>{rows}</table>
<p><button onclick="fetch('/scout').then(r=>r.text()).then(t=>out.textContent=t)">Scout via connector</button></p><pre id=out>Ready. {now.isoformat()}</pre>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/health": body=b'{"ok":true}'; ct="application/json"
        elif self.path=="/scout": body=json.dumps(scout(),indent=2).encode(); ct="application/json"
        elif self.path=="/api/items": body=json.dumps(load(),indent=2).encode(); ct="application/json"
        else: body=page().encode(); ct="text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type",ct); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass

if __name__=="__main__":
    port=int(os.environ.get("PORT","8080")); print(f"Deadline Elf on :{port}"); ThreadingHTTPServer(("0.0.0.0",port),H).serve_forever()
