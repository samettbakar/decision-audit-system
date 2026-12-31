# Decision Audit System: Stok kararı para kazandırdı mı?

Bağımsız proje, canlı · Kasım–Aralık 2026 · [English](README.md)

**[Canlı hâlini gör](https://samettbakar.github.io/decision-audit-system/?lang=tr)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision-audit-dark.svg">
  <img src="assets/decision-audit-light.svg" alt="Planlamacının stok artışı iki kez denetlenir. Gerekçe doğru mu? 56 sentetik test vakasının 55'inde doğru karar. Sattı mı? 184 simüle artış 7.275 dolar bağladı. Son kararı insan verir." width="100%">
</picture>

## Çıkış noktası

Planlamacı, planlama sisteminin talep tahminini artırır ya da azaltır. Deneyimime göre sistem burada fren gibi çalışır: tahmin 100 iken planlamacı 120 girerse 110'a, 80 girerse 90'a çeker. Değişikliği kaydeder ama planlamacının bunu neden yaptığını ve yazdığı gerekçenin doğru olup olmadığını bilmez.

Planlamacı, sistemin kestiği artışı emniyet stoğu veya stok günü gibi başka bir ayara da yazabilir; tahmin raporu bunu göstermez. Gerekçe alanı ise çoğu zaman boş kalır ya da asıl nedeni anlatmaz.

Geriye iki soru kalır: Planlamacının yazdığı gerekçe doğru muydu? Planlamacı, AI kullanan planlama sisteminin talep tahminini değiştirdiğinde bu değişiklik satış getirdi mi?

Perakendede 10 yılı aşkın deneyimim var; bu değişiklikleri ben de yapıyordum. Bizde de gerekçe alanı her hafta aynı cümleyle ya da "üst yönetim kararı" gibi itiraz edilemeyen bir kalıpla doldurulurdu. Başka planlamacılarla da görüştüm ve cevaplarını aldım; gerekçe alanı için onlar da aynı tabloyu anlattı. Sistemi bu iki soruyu cevaplamak için kurdum.

## Nasıl çalışıyor

1. **Karşılaştırır:** Sistemin tahminini, planlamacının girdiği rakamı, son tahmini ve gerçek satışı yan yana koyar. Artırmanın ya da azaltmanın tahmini iyileştirip iyileştirmediğini gösterir.
2. **Bulur:** Tahminde görünmeyen, başka ayarlara yazılmış artışları çıkarır.
3. **Gerekçeyi denetler:** Artış için yazılan gerekçeyi Türkçe ve İngilizce toplantı notlarında ve e-postalarda arar (hibrit RAG). AI kanıtı okur, hükmü sabit kurallar verir: gerekçe destekleniyor, çelişiyor, kanıtsız ya da kalıp cümle.
4. **Sonucu hesaplar:** Artışı iki hafta izler; satılan ve elde kalan adedi, kâr/zararı dolar olarak gösterir. Kendi önerdiği miktarı planlamacınınkiyle yan yana koyar.
5. **Onaya sunar:** Artışın korunmasını ya da geri alınmasını önerir, son kararı insan verir. Tahmin verisi eksikse öneri üretmez. Her karar, sistem içinden değiştirilemeyen bir kayda geçer.

## Gerekçe doğru muydu? AI testi

Üç AI modeline, test için yazılmış 56 vakada "Bu artışın gerekçesi sağlam mı?" diye sordum; doğru cevaplar testten önce sabitlenmişti. Seçtiğim model ilk koşuda 55'inde doğru karar verdi, AI'sız sabit kurallar 26'da kaldı. Üç model de aynı vakada yanıldı: not artışı destekliyordu ama artış, notun desteklediğinden çok daha büyüktü. Bunun için bir büyüklük kuralı ekledim; 16 yeni vakada doğru karar sayısı 11'den 14'e çıktı.

## Satış getirdi mi? Maliyet testi

40 ayakkabı ve giyim mağazasının 36 haftalık açık verisini kullandım. Satış, stok, maliyet ve fiyat gerçek; 184 stok artışını test için ekledim, sevkiyatı stok hareketinden türettim. Bu testte yalnız artışları ölçtüm. Hiçbiri iki hafta içinde ek satış getirmedi. 112'si mağazaya ulaşmadı. Ulaşan 72'si satılmayan 160 adet ekledi ve alış maliyetiyle 7.275 dolar bağladı. Bu mağazalarda tipik olarak zaten yaklaşık 22 haftalık stok vardı.

## Servis olarak çalışıyor

Gerekçe kontrolünü, kendi vektör veritabanı ve izlemesi olan bir API'ye dönüştürdüm.

- **Vektör arama:** Aramayı PostgreSQL + pgvector'e taşıdım, BM25 ile RRF üzerinden birleştirdim; arama yapılan 55 test vakasının tamamında sonuçlar aynı kaldı.
- **API:** Değişikliği denetleyen, kanıtı getiren ve sağlık kontrolü yapan FastAPI uçları; girdi doğrulama, API anahtarı koruması ve `/docs`. Son söz insanda: servis planlama sistemine hiçbir şey yazmaz.
- **İzleme:** Langfuse her model çağrısının süresini, token'ını, tahmini maliyetini ve hatasını, ayrıca kayıtlı 56 test sonucunun skorlarını izler.
- **Kalite:** GitHub Actions her gönderimde bütün testleri çalıştırır.

GitHub Codespaces'te Docker ile kuruldu. Kod, projenin özü olan karar motorunu içerdiği için gizli; bir görüşmede memnuniyetle gösteririm.

## LLMOps ve güvenlik

AI aracı çalışıyor: 56 test vakasını denetledi, 55'inde doğru karar verdi. [Canlı sayfa](https://samettbakar.github.io/decision-audit-system/?lang=tr) bu çalışmaların kayıtlı sonuçlarını gösterir.

- **Sürüm kapısı:** Her yayından önce GitHub Actions sayıları yeniden sayar, yazma denemelerini sınar ve anahtar arar. Bir kontrol kalırsa yayın durur.
- **Canlı kontrol:** Her yayından sonra sayılar canlı sayfada yeniden sayılır.
- **İzlenebilirlik:** Her sürümün numarası, veri parmak izi ve test kaydı görünür.
- **Kayıtlı model:** gemini-3.8-flash, sıcaklık 0, vaka başına yaklaşık 431 token. Model değişirse 56 vaka yeniden çalıştırılır.
- **Güvenlik:** OWASP LLM Top 10'a göre kendi değerlendirmem canlı sayfada.
- **AWS:** AWS Lambda paketini hazırlayıp test ettim.

## Rolüm

Problemi, kapsamı ve başarı ölçütünü ben belirledim, son kararları ben verdim. Sistemi AI kodlama araçlarıyla kurdum: Python, SQL, RAG, pgvector, FastAPI, Langfuse, Docker, MCP, Gemini API.

*Veri: Jimmy Smith, "Retail Transactions and Stocks Data", Mendeley Data, CC BY 4.0 ([doi.org/10.17632/27x8mjm8k4.1](https://doi.org/10.17632/27x8mjm8k4.1)).*

## İletişim

Samet – [www.linkedin.com/in/sametbakar](https://www.linkedin.com/in/sametbakar)
