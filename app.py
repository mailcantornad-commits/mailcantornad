"""Public website. Serve a single static guide, with local fallback."""
import os, time, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

source='https://api.github.com/repos/mailcantornad-commits/mailcantornad/contents/index.html?ref=infrlo'
data=Path('index.html').read_bytes()
lock=threading.Lock()
next_check=0.0

def current():
    global data, next_check
    if time.monotonic() >= next_check and lock.acquire(False):
        try:
            next_check=time.monotonic()+90
            req=Request(source,headers={'User-Agent':'mailcantornad-site/1.0','Accept':'application/vnd.github.raw+json'})
            with urlopen(req,timeout=4) as r:
                doc=r.read(1000000)
                if r.status==200 and len(doc)<1000000 and doc.startswith(b'<!doctype html>') and b'<ul id="yazilar">' in doc:
                    data=doc
        except (OSError,ValueError):
            pass
        finally:
            lock.release()
    return data

class Guide(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split('?',1)[0] not in ('/','/index.html'):
            self.send_error(404)
            return
        content=current()
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header('Cache-Control','public, max-age=30')
        self.send_header('Content-Length',str(len(content)))
        self.end_headers()
        if self.command=='GET':self.wfile.write(content)
    do_HEAD=do_GET

if __name__=='__main__':
    ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','5000'))),Guide).serve_forever()
