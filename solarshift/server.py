from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
from pathlib import Path
import json,sys
from .core import Appliance,simulate,CITIES
ROOT=Path(__file__).resolve().parents[1]
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(ROOT / "static"),**kwargs)
 def do_GET(self):
  u=urlparse(self.path)
  if u.path=="/api/cities": return self.respond({"cities":list(CITIES)})
  if u.path=="/api/simulate":
   q=parse_qs(u.query)
   try:
    city=q.get('city',['Santiago'])[0]
    appliance=Appliance(power_kw=float(q.get('load_kw',['2'])[0]),duration_h=int(q.get('duration_h',['2'])[0]),
      window_start=int(q.get('window_start',['9'])[0]),window_end=int(q.get('window_end',['22'])[0]),fixed_start=int(q.get('fixed_start',['18'])[0]))
    return self.respond(simulate(city,pv_kw=float(q.get('pv_kw',['5'])[0]),base_load_kw=float(q.get('base_kw',['0.35'])[0]),appliance=appliance))
   except Exception as e: return self.respond({"error":str(e)},400)
  if u.path=="/": self.path="/index.html"
  return super().do_GET()
 def respond(self,data,status=200):
  b=json.dumps(data).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
if __name__=='__main__':
 port=int(sys.argv[1]) if len(sys.argv)>1 else 3000
 print(f'SolarShift Chile on http://127.0.0.1:{port}')
 ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
