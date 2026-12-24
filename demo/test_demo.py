"""Demo testi ve sürüm kapısı: sayılar, salt okunurluk, anahtar taraması. Bir kontrol kalırsa çıkış kodu 1.

  python3 bulut-demo/test_demo.py                  yerel klasör (varsa ../.env içindeki gerçek anahtarları da arar)
  docker build                                     aynı test paketin içinde koşar; kalırsa paket oluşmaz
  python3 bulut-demo/test_demo.py --canli <link>   yayındaki demoyu dışarıdan sınar
"""

import base64
import gzip
import hashlib
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PAKET = Path(os.environ.get("PAKET", HERE))
ICERIK = {"app.py", "index.html", "demo.json", "onizleme.png", "font/archivo-latin.woff2",
          "font/archivo-latin-ext.woff2", "font/OFL.txt"}
BEKLENEN = {"artış": 184, "ek satış": 0, "ulaşan": 72, "ulaşmayan": 112, "adet": 160, "bağlı para ($)": 7275,
            "AI doğru": 55, "vaka": 56, "sabit kural doğru": 26}
ANAHTAR = re.compile(rb"AIza[0-9A-Za-z_-]{30,}|nvapi-[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z_-]{20,}|AKIA[0-9A-Z]{16}|"
                     rb"gh[pousr]_[0-9A-Za-z]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY|(?:API_KEY|SECRET|TOKEN)\s*=\s*['\"]?\w{12,}")
sonuclar = []


def kontrol(ad, gecti, ek=""):
    sonuclar.append(bool(gecti))
    print(f"  {'GEÇTİ' if gecti else 'KALDI'}  {ad}{' | ' + str(ek) if ek != '' else ''}")


def say(veri):
    """Özet alanına güvenmez; ekrandaki satırları tek tek sayar."""
    a, v = veri["artislar"], veri["vakalar"]
    return {"artış": len(a), "ek satış": sum(x["ek_satis"] for x in a), "ulaşan": sum(x["ulasti"] for x in a),
            "ulaşmayan": sum(not x["ulasti"] for x in a), "adet": sum(x["kalan"] for x in a),
            "bağlı para ($)": round(sum(x["bagli"] for x in a)), "AI doğru": sum(x["ai_dogru"] for x in v),
            "vaka": len(v), "sabit kural doğru": sum(x["kural_dogru"] for x in v)}


def sayilar(veri):
    print("1. Sayılar aynı mı")
    for ad, deger in say(veri).items():
        kontrol(ad, deger == BEKLENEN[ad], f"beklenen {BEKLENEN[ad]:,}, bulunan {deger:,}")
    ikili = [(x["ai"] == "TEMİZ") == (x["beklenen"] == "TEMİZ") for x in veri["vakalar"]]
    kontrol("AI kararı, beklenen hükümle yeniden karşılaştırıldı", ikili == [x["ai_dogru"] for x in veri["vakalar"]], f"{sum(ikili)}/56")


def ekran(html, veri):
    print("2. Ekrandaki yazılar veriyle aynı mı")
    a, o, m = veri["artislar"], veri["ozet"], veri["modeller"][0]
    gizli = sum("P1" in x["isaret"] for x in a)
    for ad, metinler in {
        "184 artış, ek satış yok": ["184 stock increases, no extra sale", "184 stok artışı, iki haftada ek satış yok"],
        "72 / 160 / 7.275": ["72 reached the store", "160 extra units", "$7,275 tied up", "72'si mağazaya ulaştı", "160 ek adedin", "7.275 dolar"],
        "112": ["112 never reached", "112'si mağazaya ulaşmadı"],
        "55/56": ["judged 55 of 56", "56 gerekçenin 55'inde"],
        f"tahminde görünmeyen {gizli}": [f"{gizli} of the 184", f"184 simüle artışın {gizli}'ü"],
        f"tam neden {m['neden_dogru']}/56": [f"{m['neden_dogru']} of 56", f"56 vakanın {m['neden_dogru']}'unda"],
        f"elde tutma {-o['net']}": [f"${-o['net']}", f"{-o['net']}".replace(".", ",") + " dolar"],
        "büyüklük kuralı": [f"from {veri['buyukluk']['once']} to {veri['buyukluk']['sonra']}", f"{veri['buyukluk']['once']}'den {veri['buyukluk']['sonra']}'e"],
        "simüle etiketi": ["The 184 increases are simulated", "184 artış simüledir"],
        "veri kaynağı": ["Jimmy Smith", "Retail Transactions and Stocks Data", "Mendeley Data", "CC BY 4.0"],
    }.items():
        eksik = [x for x in metinler if x not in html]
        kontrol(ad, not eksik, f"eksik: {eksik}" if eksik else "")


def istek(app, metot, yol, basliklar=None):
    r = app.handler({"rawPath": yol, "headers": basliklar or {}, "body": '{"artis":0}',
                     "requestContext": {"http": {"method": metot}, "domainName": "ornek.lambda-url.on.aws"}})
    return r["statusCode"], r["headers"], base64.b64decode(r["body"])


def salt_okunur():
    print("3. Demo üzerinden veri değiştirilemiyor mu")
    sys.path.insert(0, str(PAKET))
    import io
    from contextlib import redirect_stdout
    import app
    once = {p: hashlib.sha256((PAKET / p).read_bytes()).hexdigest() for p in ICERIK}
    gunluk = io.StringIO()
    with redirect_stdout(gunluk):
        yazma = {m: istek(app, m, "/demo.json")[0] for m in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS")}
        kacak = {y: istek(app, "GET", y)[0] for y in ("/.env", "/../.env", "/%2e%2e/.env", "/app.py", "/fva.db", "/demo.json/", "/.git/config")}
        s1, b1, sayfa = istek(app, "GET", "/")
        s2, _, veri = istek(app, "GET", "/demo.json")
        s3, b3, sikisik = istek(app, "GET", "/demo.json", {"accept-encoding": "gzip"})
        s4, _, saglik = istek(app, "GET", "/health")
        istek(app, "GET", "/gizli-soru?ad=samet")
    kontrol("yazma denemeleri reddedildi", set(yazma.values()) == {405}, yazma)
    kontrol("dosya kaçırma denemeleri reddedildi", set(kacak.values()) == {404}, f"{len(kacak)} yol, hepsi 404")
    kontrol("sayfa, veri ve sağlık kontrolü açılıyor", (s1, s2, s3, s4) == (200,) * 4)
    kontrol("sunulan veri dosyayla birebir aynı", hashlib.sha256(veri).hexdigest() == once["demo.json"] and gzip.decompress(sikisik) == veri)
    kontrol("sağlık kontrolü verinin parmak izini veriyor", json.loads(saglik)["veri_sha256"] == once["demo.json"])
    kontrol("denemelerden sonra dosyalar değişmedi", all(hashlib.sha256((PAKET / p).read_bytes()).hexdigest() == h for p, h in once.items()))
    kontrol("güvenlik başlıkları var, dış kaynak kapalı", "default-src 'none'" in b1["content-security-policy"] and b1["x-content-type-options"] == "nosniff")
    kontrol("paylaşım görseli tam adresle", b'content="https://ornek.lambda-url.on.aws/onizleme.png"' in sayfa and b"{{" not in sayfa)
    kaynak = (PAKET / "app.py").read_text(encoding="utf-8")
    yasak = [k for k in ("sqlite3", "genai", "requests", "urllib", "socket", "subprocess", ".write_", "eval(", "exec(") if k in kaynak]
    kontrol("kodda veritabanı, AI, dış bağlantı, dosya yazma yok", not yasak, yasak or "")
    kontrol("günlükte istek metni yok", "samet" not in gunluk.getvalue() and "gizli-soru" not in gunluk.getvalue())


def anahtar():
    print("4. Pakette anahtar var mı")
    dosyalar = [p for p in PAKET.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    if PAKET != HERE:
        kontrol("pakette yalnız izin verilen dosyalar", {str(p.relative_to(PAKET)) for p in dosyalar} == ICERIK, f"{len(dosyalar)} dosya")
    bulunan = [p.name for p in dosyalar if p.name != "test_demo.py" and ANAHTAR.search(p.read_bytes())]
    kontrol("bilinen anahtar biçimi yok", not bulunan, bulunan or f"{len(dosyalar)} dosya tarandı")
    env = HERE.parent / ".env"
    if env.exists():
        gercek = [s.split("=", 1)[1].strip().strip("'\"").encode() for s in env.read_text().splitlines() if "=" in s]
        gercek = [g for g in gercek if len(g) > 8]
        sizan = [p.name for p in dosyalar if any(g in p.read_bytes() for g in gercek)]
        kontrol(".env içindeki gerçek anahtarlar dosyalarda yok", gercek and not sizan, sizan or f"{len(gercek)} anahtar arandı, değerleri yazılmadı")


def canli(link):
    import urllib.error
    import urllib.request
    link = link.rstrip("/")

    def ac(yol, metot="GET"):
        try:
            with urllib.request.urlopen(urllib.request.Request(link + yol, method=metot, data=b"{}" if metot != "GET" else None), timeout=30) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, b""
    veri = ac("/demo.json")[1]
    sayilar(json.loads(veri))
    ekran(ac("/")[1].decode(), json.loads(veri))
    print("3. Canlıda veri değiştirilemiyor mu")
    kontrol("yazma denemeleri reddedildi", {ac("/demo.json", m)[0] for m in ("POST", "PUT", "DELETE")} == {405})
    s = json.loads(ac("/health")[1])
    kontrol("yayındaki veri bu klasördekiyle aynı", s["veri_sha256"] == hashlib.sha256((HERE / "demo.json").read_bytes()).hexdigest(), f"{s['barindirma']}, sürüm {s['surum']}")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--canli":
        canli(sys.argv[2])
    else:
        veri = json.loads((PAKET / "demo.json").read_text(encoding="utf-8"))
        sayilar(veri)
        ekran((PAKET / "index.html").read_text(encoding="utf-8"), veri)
        salt_okunur()
        anahtar()
    print(f"Sonuç: {sum(sonuclar)}/{len(sonuclar)} geçti")
    return 0 if all(sonuclar) else 1


if __name__ == "__main__":
    sys.exit(main())
