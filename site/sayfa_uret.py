"""GitHub Pages sürümü: aynı index.html ve data.json'dan sunucusuz sayfa üretir, sonra ürettiğini sınar.

  python3 sayfa_uret.py <klasör>           sayfayı üretir ve sınar; bir kontrol kalırsa çıkış kodu 1
  python3 sayfa_uret.py --canli <link>     yayındaki sayfayı dışarıdan sınar

index.html ve data.json değişmez. Yalnız barındırmaya bağlı cümleler değiştirilir; biri bulunamazsa üretim durur.
"""

import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app
import test_site as td

ADRES = os.environ.get("SITE_ADRES", "https://samettbakar.github.io/decision-audit-system").rstrip("/")
SURUM = os.environ.get("SITE_SURUM", "yerel")
DOSYALAR = {"index.html", "data.json", "health.json", "ikon.svg", "onizleme.png", "font/archivo-latin.woff2",
            "font/archivo-latin-ext.woff2", "font/OFL.txt"}

# (eski, yeni, kaç kez geçmeli). Sayı tutmazsa üretim durur: sayfada yanlış barındırma bilgisi kalmaz.
DEGISIM = [
    ("{{ADRES}}", ADRES, 2),
    ("{{BARINDIRMA}}", "", 1),
    ("{{SURUM}}", SURUM, 1),
    ('href="/ikon.svg"', 'href="ikon.svg"', 1),
    ("url(/font/", "url(font/", 2),
    ('fetch("/data.json")', 'fetch("data.json")', 1),
    ('a.href = "/health"', 'a.href = "health.json"', 1),
    ('textContent += ", AWS Lambda"', 'textContent += ", GitHub Actions"', 1),
    ("if (LAMBDA) $(", "$(", 1),
    ("`Local preview. Version ${s}.`", "`Running on GitHub Pages. Version ${s}.`", 1),
    ("`Yerel önizleme. Sürüm ${s}.`", "`GitHub Pages üzerinde çalışıyor. Sürüm ${s}.`", 1),
    ('"A Docker image that only shows recorded results, with a release gate, a health check and logs without personal data."',
     '"A read-only page on GitHub Pages that only shows recorded results. GitHub Actions runs the release gate first; if a check fails, nothing is published."', 1),
    ('"Yalnız kayıtlı sonuçları gösteren bir Docker paketi: sürüm kapısı, sağlık kontrolü ve kişisel veri içermeyen günlük."',
     '"GitHub Pages üzerinde, yalnız kayıtlı sonuçları gösteren salt okunur bir sayfa. Önce GitHub Actions sürüm kapısını çalıştırır; bir kontrol kalırsa hiçbir şey yayınlanmaz."', 1),
    ("The Docker build recounts the results from the records and stops if one figure on this page changes.",
     "GitHub Actions recounts the results from the records before every release and stops if one figure on this page changes.", 1),
    ("Docker paketi hazırlanırken sonuçlar kayıtlardan yeniden sayılır; bu sayfadaki bir rakam bile değişirse paket oluşmaz.",
     "GitHub Actions her yayından önce sonuçları kayıtlardan yeniden sayar; bu sayfadaki bir rakam bile değişirse yayın durur.", 1),
    ("Direct dependencies and the Docker base image are pinned. This page runs on the Python standard library only.",
     "Direct dependencies, the Docker base image and the GitHub Actions steps are pinned. This page is built with the Python standard library only.", 1),
    ("Doğrudan bağımlılıkların ve Docker taban paketinin sürümü sabit. Bu sayfa yalnız Python standart kütüphanesiyle çalışır.",
     "Doğrudan bağımlılıkların, Docker taban paketinin ve GitHub Actions adımlarının sürümü sabit. Bu sayfa yalnız Python standart kütüphanesiyle üretilir.", 1),
]


def sayfa():
    html = (HERE / "index.html").read_text(encoding="utf-8")
    for eski, yeni, kac in DEGISIM:
        if html.count(eski) != kac:
            sys.exit(f"DURDU: {html.count(eski)} kez bulundu, {kac} olmalı: {eski[:70]}")
        html = html.replace(eski, yeni)
    # GitHub Pages özel başlık göndermez; aynı içerik kuralı sayfanın içine yazılır (frame-ancestors orada geçersiz).
    csp = app._csp(html).replace("; frame-ancestors 'none'", "")
    ust = f'<meta http-equiv="Content-Security-Policy" content="{csp}">\n<meta name="referrer" content="no-referrer">\n'
    return html.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n' + ust, 1)


def uret(hedef):
    hedef.mkdir(parents=True, exist_ok=True)
    (hedef / "font").mkdir(exist_ok=True)
    (hedef / "index.html").write_text(sayfa(), encoding="utf-8")
    (hedef / "ikon.svg").write_bytes(app.IKON)
    for ad in ("data.json", "onizleme.png", "font/archivo-latin.woff2", "font/archivo-latin-ext.woff2", "font/OFL.txt"):
        shutil.copyfile(HERE / ad, hedef / ad)
    (hedef / "health.json").write_text(json.dumps(
        {"status": "ok", "version": SURUM, "data_sha256": app.VERI_OZETI, "live_ai_calls": False, "read_only": True,
         "hosting": "GitHub Pages", "release_log": os.environ.get("SITE_KAYIT", "")}, indent=1), encoding="utf-8")


def sina(hedef):
    veri = json.loads((hedef / "data.json").read_text(encoding="utf-8"))
    html = (hedef / "index.html").read_text(encoding="utf-8")
    td.sayilar(veri)
    td.ekran(html, veri)
    print("3. Üretilen sayfa doğru mu")
    dosyalar = {str(p.relative_to(hedef)): p.read_bytes() for p in hedef.rglob("*") if p.is_file()}
    td.kontrol("yalnız izin verilen dosyalar", set(dosyalar) == DOSYALAR, sorted(set(dosyalar) ^ DOSYALAR) or f"{len(dosyalar)} dosya")
    td.kontrol("veri kaynağıyla birebir aynı", hashlib.sha256(dosyalar["data.json"]).hexdigest() == app.VERI_OZETI)
    td.kontrol("AWS ya da doldurulmamış alan kalmadı", not re.search(r"\{\{|Local preview|Yerel önizleme", html) and "GitHub Pages" in html)
    td.kontrol("kök adrese bağlı yol yok", not re.search(r'(?:href|src|url|fetch)(?:="|\(|\(")/(?!/)|a\.href = "/', html))
    td.kontrol("içerik kuralı sayfada, dış kaynak kapalı", html.index("default-src 'none'") < html.index("<style>"))
    td.kontrol("paylaşım görseli tam adresle", f'content="{ADRES}/onizleme.png"' in html)
    td.kontrol("form ve yazma isteği yok", not re.search(r"<form|method:|XMLHttpRequest|sendBeacon|WebSocket", html))
    bulunan = [ad for ad, b in dosyalar.items() if td.ANAHTAR.search(b)]
    td.kontrol("bilinen anahtar biçimi yok", not bulunan, bulunan or f"{len(dosyalar)} dosya tarandı")


def canli(link):
    import urllib.error
    import urllib.request
    link = link.rstrip("/")

    def ac(yol, metot="GET"):
        istek = urllib.request.Request(link + yol, method=metot, data=b"{}" if metot != "GET" else None)
        try:
            with urllib.request.urlopen(istek, timeout=30) as r:
                return r.status, r.headers.get("content-type", ""), r.read()
        except urllib.error.HTTPError as e:
            return e.code, "", b""

    saglik = {}
    for _ in range(12):  # yeni sürümün yayılması biraz sürebilir
        durum, _, govde = ac(f"/health.json?t={time.time_ns()}")
        saglik = json.loads(govde) if durum == 200 else {}
        if saglik and SURUM in ("yerel", saglik["version"]):
            break
        time.sleep(10)
    veri = json.loads(ac("/data.json")[2])
    html = ac("/")[2].decode()
    td.sayilar(veri)
    td.ekran(html, veri)
    print("3. Canlı sayfa doğru mu")
    td.kontrol("yayındaki veri bu klasördekiyle aynı", saglik.get("data_sha256") == app.VERI_OZETI, f"sürüm {saglik.get('version')}")
    if SURUM != "yerel":
        td.kontrol("yayındaki sürüm bu sürüm", saglik.get("version") == SURUM)
    yazma = {m: ac("/data.json", m)[0] for m in ("POST", "PUT", "DELETE")}
    td.kontrol("yazma denemeleri reddedildi", all(400 <= k < 500 for k in yazma.values()), yazma)
    gorsel = re.search(r'property="og:image" content="([^"]+)"', html).group(1)
    durum, tur, govde = ac(gorsel[len(link):]) if gorsel.startswith(link) else (0, "", b"")
    td.kontrol("LinkedIn kapak görseli açılıyor", durum == 200 and tur == "image/png" and len(govde) > 10000, gorsel)
    td.kontrol("sayfa GitHub Pages yazıyor", "Running on GitHub Pages" in html)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--canli":
        canli(sys.argv[2])
    elif len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        hedef = Path(sys.argv[1]).resolve()
        uret(hedef)
        sina(hedef)
    else:
        sys.exit(__doc__)
    gecen, hepsi = sum(td.sonuclar), len(td.sonuclar)
    print(f"Sonuç: {gecen}/{hepsi} geçti")
    return 0 if gecen == hepsi else 1


if __name__ == "__main__":
    sys.exit(main())
