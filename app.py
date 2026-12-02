"""Start a local-only HTTP server. No API keys or external data transfers."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from engine import analyze, calendar_event
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path!='/': self.send_error(404); return
  data=Path(__file__).with_name('index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(data)
 def do_POST(self):
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=100000: raise ValueError('輸入大小不符')
   obj=json.loads(self.rfile.read(n));
   if self.path=='/analyze': result=analyze(obj['text']); mime='application/json'; data=json.dumps(result,ensure_ascii=False).encode()
   elif self.path=='/calendar': data=calendar_event(obj['title'],obj['date']).encode(); mime='text/calendar'
   else: self.send_error(404); return
   self.send_response(200); self.send_header('Content-Type',mime+'; charset=utf-8'); self.end_headers(); self.wfile.write(data)
  except (ValueError,KeyError,TypeError) as e:
   self.send_response(400); self.send_header('Content-Type','application/json; charset=utf-8'); self.end_headers(); self.wfile.write(json.dumps({'error':str(e)},ensure_ascii=False).encode())
if __name__=='__main__':
 print('CampusCompass 2.1: http://127.0.0.1:8000', flush=True); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
