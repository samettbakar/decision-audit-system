# SENSE – Parametre Değişikliği Ajanı

Tedarik planınızdaki her parametre değişikliğinin gerçekten işe yarayıp yaramadığını söyleyen bir planlama ajanı. İş planlaması için geliştirdiğim kişisel çok ajanlı sistem SENSE'in bir parçası.

## Sorun

Tahmin Değeri Katkısı (FVA), planlamacıların tahminde yaptığı düzenlemelerin doğruluğu artırıp artırmadığını kontrol eder. Ancak planlamacıların pek çok kararı tahmine hiç yansımaz. Bu kararlar parametrelere işlenir: tampon / stokta bulunma günü, güvenlik stoğu, tedarik süresi. Bu değişiklikler gerçek stoğu ve gerçek parayı etkiler; standart FVA bunları göremez.

## Ajan ne yapar?

- Tahminde görünmeyen talebi ekleyen parametre değişikliklerini bulur.
- Her değişikliğin gerçek sonucunu bir kararla belirtir: **işe yaradı** veya **işe yaramadı**; sonucu adet ve dolar cinsinden gösterir.
- Kendi önerdiği miktarı planlamacının miktarının yanında sunar ve ikisinin de kârını / zararını gösterir.
- Tahmine değer katkısını ürün × mağaza düzeyinde ölçer.
- Şirketin elindeki verilerle çalışır. Bir tablo eksikse, analiz başarısız olmak yerine o analizi atlar ve bunu belirtir.

## Neden önemli?

- Satılmayan parametre değişikliklerinin yol açtığı stok ve bağlı kalan parayı gösterir.
- Planlamacılara yalnızca bir uyarı değil, savunulabilir bir ölçüm sunar.
- Tahmin odaklı analiz ile tedarik kararları arasındaki boşluğu kapatır.

## Nerelerde kullanılabilir?

- Perakende ve giyim / ayakkabı ikmal ve tahsis ekiplerinde.
- S&OP / IBP değerlendirmelerinde: hangi tahmin düzeltmelerinin ve parametre değişikliklerinin korunmaya değer olduğunu belirlemek için.
- Planlama platformlarının (o9, Kinaxis, SAP IBP, Blue Yonder) yanında, platformu değiştirmeden bir tanılama katmanı olarak.

## İlk sonuçlar – açık veriler

Veri: Mendeley "Retail Transactions and Stocks Data" (CC BY 4.0), ayakkabı ve giyim, 40 mağaza, 36 hafta; alt kategori × mağaza düzeyinde (765 seri) test edildi.
Gerçek veriler: satış, stok, birim maliyeti ve fiyat. **Simüle edilen:** planlamacı ve parametre değişiklikleri (açık verilerde gerçek değişiklik kayıtları yok). **Türetilen:** stok hareketinden hesaplanan sevkiyatlar. Her değişiklik, ürün mağazaya ulaştıktan sonraki 2 haftalık dönemde ölçülür. Tutarlar USD cinsindendir.

- Ölçülen 184 parametre artışının hiçbiri 2 hafta içinde ek bir birim satış sağlamadı.
- 112'si rafa hiç ulaşmadı (o hafta sevkiyat yapılmadı).
- Rafa ulaşan 72 değişiklik, satılmayan 160 birim ekledi: **maliyeti üzerinden 7.275 $ bağlı kaldı**. Bu mağazalarda zaten 20 haftadan fazla satışa yetecek stok vardı (medyan 22 hafta).
- Ajanın planlamacıya kıyasla önerdiği miktar (test): ajan 179 puanlanan vakanın 69'unda daha iyi, 85'inde eşit, 25'inde daha kötü sonuç verdi.

Satış ve stok tepkisi gerçektir; değişiklikler gerçek planlamacı kararları değildir. Gerçek dünyadaki oranları ölçmek için şirket verileri gerekir.

## Durum

Çalışan bir prototip. Gerçek planlama verileriyle (bir tahmin tablosu ve anonimleştirilmiş parametre değişiklik günlüğü) test etmek için iş ortakları aranıyor.

## İletişim

Samet – www.linkedin.com/in/sametbakar
