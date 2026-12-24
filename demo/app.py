"""Decision Audit System: salt okunur bulut demosu (AWS Lambda + yerel).

Kayıtlı sonuçları gösterir. Veritabanı, AI çağrısı, form ve yazma yolu yoktur: yalnız GET / HEAD, yalnız aşağıdaki
sabit yollar. Dosyalar açılışta bir kez belleğe okunur; istekten gelen hiçbir metin dosya yolu olarak kullanılmaz.
Yalnız Python standart kütüphanesi.

Yerel: python3 app.py [port]     Lambda: app.handler (Function URL)
"""

import base64
import gzip
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SURUM = os.environ.get("DEMO_SURUM", "yerel")
LAMBDA = bool(os.environ.get("AWS_LAMBDA_FUNCTION_NAME"))
BOLGE = os.environ.get("AWS_REGION", "") if LAMBDA else ""

SAYFA = (HERE / "index.html").read_text(encoding="utf-8")
VERI = (HERE / "demo.json").read_bytes()
OZET = json.loads(VERI)["ozet"]
VERI_OZETI = hashlib.sha256(VERI).hexdigest()


def _csp(html):
    """Sayfa içi betik ve stil yalnız özetleriyle çalışır; başka kaynaktan hiçbir şey yüklenmez."""
    def ozetler(etiket):
        return " ".join("'sha256-" + base64.b64encode(hashlib.sha256(g.encode()).digest()).decode() + "'"
                        for g in re.findall(rf"<{etiket}>(.*?)</{etiket}>", html, re.S))
    return (f"default-src 'none'; script-src {ozetler('script')}; style-src {ozetler('style')}; "
            "font-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; "
            "frame-ancestors 'none'")


GUVENLIK = {
    "content-security-policy": _csp(SAYFA),
    "x-content-type-options": "nosniff",
    "referrer-policy": "no-referrer",
    "permissions-policy": "camera=(), microphone=(), geolocation=()",
    "strict-transport-security": "max-age=31536000",
}
IKON = (b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path fill="#ffc629" stroke="#8f6700" d="M1.5 8.5h6v5h-6zM8.5 8.5h6v5h-6zM5 2.5h6v5H5z"/></svg>')
DOSYA = {
    "/ikon.svg": ("image/svg+xml", IKON),
    "/demo.json": ("application/json; charset=utf-8", VERI),
    "/onizleme.png": ("image/png", (HERE / "onizleme.png").read_bytes()),
    "/font/archivo-latin.woff2": ("font/woff2", (HERE / "font" / "archivo-latin.woff2").read_bytes()),
    "/font/archivo-latin-ext.woff2": ("font/woff2", (HERE / "font" / "archivo-latin-ext.woff2").read_bytes()),
}
METIN = ("text/html", "application/json", "text/plain")
ALAN = re.compile(r"^[a-z0-9.-]+(:\d+)?$")


def saglik():
    return json.dumps({"durum": "ok", "surum": SURUM, "veri_sha256": VERI_OZETI, "canli_ai_cagrisi": False,
                       "salt_okunur": True, "barindirma": f"AWS Lambda {BOLGE}".strip() if LAMBDA else "yerel",
                       "ozet": OZET}, ensure_ascii=False).encode()


def yanit(metot, yol, alan="", gzip_olur=False):
    """(durum kodu, başlıklar, gövde). Tek giriş noktası; Lambda ve yerel sunucu bunu çağırır."""
    baslik = dict(GUVENLIK)
    if metot not in ("GET", "HEAD"):
        durum, tur, govde = 405, "text/plain; charset=utf-8", b"Read-only demo: only GET is accepted.\n"
        baslik["allow"] = "GET, HEAD"
    elif yol == "/":
        adres = f"https://{alan}" if ALAN.match(alan or "") else ""
        html = SAYFA.replace("{{ADRES}}", adres).replace("{{BARINDIRMA}}", BOLGE).replace("{{SURUM}}", SURUM)
        durum, tur, govde = 200, "text/html; charset=utf-8", html.encode()
        baslik["cache-control"] = "public, max-age=300"
    elif yol == "/health":
        durum, tur, govde = 200, "application/json; charset=utf-8", saglik()
        baslik["cache-control"] = "no-store"
    elif yol in DOSYA:
        durum, (tur, govde) = 200, DOSYA[yol]
        baslik["cache-control"] = "public, max-age=86400" if yol != "/demo.json" else "public, max-age=300"
    else:
        durum, tur, govde = 404, "text/plain; charset=utf-8", b"Not found. Open / for the demo.\n"
    baslik["content-type"] = tur
    if gzip_olur and tur.split(";")[0] in METIN and len(govde) > 1000:
        govde = gzip.compress(govde, 6, mtime=0)
        baslik["content-encoding"] = "gzip"
        baslik["vary"] = "accept-encoding"
    return durum, baslik, b"" if metot == "HEAD" else govde


def kayit(metot, yol, durum, basla):
    """CloudWatch için tek satır JSON. IP, tarayıcı ve sorgu metni yazılmaz (kişisel veri tutulmaz)."""
    bilinen = yol if yol in DOSYA or yol in ("/", "/health") else "diger"
    print(json.dumps({"olay": "istek", "metot": metot if metot in ("GET", "HEAD") else "yazma-denemesi", "yol": bilinen,
                      "durum": durum, "ms": round((time.perf_counter() - basla) * 1000, 2), "surum": SURUM}), flush=True)


def handler(event, context=None):
    basla = time.perf_counter()
    http = (event.get("requestContext") or {}).get("http") or {}
    metot, yol = http.get("method", "GET"), event.get("rawPath") or "/"
    alan = (event.get("requestContext") or {}).get("domainName", "")
    kabul = (event.get("headers") or {}).get("accept-encoding", "")
    durum, baslik, govde = yanit(metot, yol, alan, "gzip" in kabul)
    kayit(metot, yol, durum, basla)
    return {"statusCode": durum, "headers": baslik, "isBase64Encoded": True, "body": base64.b64encode(govde).decode()}


def yerel(port):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class Istek(BaseHTTPRequestHandler):
        def _cevap(self):
            basla = time.perf_counter()
            yol = self.path.split("?")[0]
            durum, baslik, govde = yanit(self.command, yol, "", "gzip" in self.headers.get("accept-encoding", ""))
            self.send_response(durum)
            for k, v in baslik.items():
                self.send_header(k, v)
            self.send_header("content-length", str(len(govde)))
            self.end_headers()
            self.wfile.write(govde)
            kayit(self.command, yol, durum, basla)

        do_GET = do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = _cevap

        def log_message(self, *a):
            pass

    print(f"http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Istek).serve_forever()


if __name__ == "__main__":
    yerel(int(sys.argv[1]) if len(sys.argv) > 1 else 8080)
