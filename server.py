from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json, uuid, mimetypes, email
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / 'data'
DATA_FILE = DATA_DIR / 'modpacks.json'
MEDIA_DIR = DATA_DIR / 'media' 
DATA_DIR.mkdir(exist_ok=True); MEDIA_DIR.mkdir(exist_ok=True)
if not DATA_FILE.exists(): DATA_FILE.write_text('[]', encoding='utf-8')

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/data':
            try: data=json.loads(DATA_FILE.read_text(encoding='utf-8'))
            except Exception: data=[]
            self.send_json(data); return
        super().do_GET()

    def send_json(self, obj, status=200):
        raw=json.dumps(obj,ensure_ascii=False).encode('utf-8')
        self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_POST(self):
        if self.path == '/api/data':
            try:
                n=int(self.headers.get('Content-Length','0')); data=json.loads(self.rfile.read(n).decode('utf-8'))
                if not isinstance(data,list): raise ValueError('data must be list')
                tmp=DATA_FILE.with_suffix('.tmp'); tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8'); tmp.replace(DATA_FILE)
                self.send_json({'ok':True})
            except Exception as e: self.send_json({'ok':False,'error':str(e)},400)
            return
        if self.path == '/api/upload':
            try:
                n=int(self.headers.get('Content-Length','0')); body=self.rfile.read(n)
                msg=email.message_from_bytes(b'Content-Type: '+self.headers.get('Content-Type','').encode()+b'\r\n\r\n'+body)
                saved=[]
                for part in msg.walk():
                    if part.get_content_maintype() == 'multipart': continue
                    filename=part.get_filename()
                    if not filename: continue
                    safe=''.join(c for c in Path(filename).name if c.isalnum() or c in '._-') or 'image'
                    ext=Path(safe).suffix.lower() or mimetypes.guess_extension(part.get_content_type()) or '.bin'
                    stem=Path(safe).stem[:80]
                    out=MEDIA_DIR/(f'{uuid.uuid4().hex}_{stem}{ext}')
                    out.write_bytes(part.get_payload(decode=True) or b'')
                    saved.append('/data/media/'+out.name)
                if not saved: raise ValueError('Файл не найден')
                self.send_json({'ok':True,'files':saved})
            except Exception as e: self.send_json({'ok':False,'error':str(e)},400)
            return
        self.send_error(404)

    def log_message(self, format, *args): print(format % args)

print('Modpack Vault: http://localhost:8000')
ThreadingHTTPServer(('127.0.0.1',8000), Handler).serve_forever()
