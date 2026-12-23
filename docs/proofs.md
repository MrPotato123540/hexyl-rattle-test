# Ne kanıtlandı

Rattle sürümünün kodu `rattle/src/`, okunması kolay tanımlar `rattle/specs/Lib.antt`, kanıtlar `rattle/proofs/` altında. `bazel build //:hexview` bütün kanıtlar denetlenmeden programı bağlamıyor; bunu her değişiklikte `.github/workflows/prove.yml` yapıyor. Kanıtlarda hiç aksiyom yok ve kanıtlı hedefte kanıtsız (`proved = False`) bir modül yok.

Program iki parçaya ayrıldı. `render.rt` girdinin satırlarını hexyl'in metnine çeviriyor ve hiç okuma ya da yazma yapmıyor; `output.rt` yazılacak baytları topluyor. `main.rt` argümanları okuyor, girdiyi 8 KiB'lık bir tamponla okuyup tam satırlara bölüyor ve çıktıyı yazıyor. Kanıtlar ilk iki dosya üzerine kurulu; `main.rt` için yalnızca bellek güvenliği kanıtlandı.

## Teoremler

### K0: Bellek güvenliği

Rattle, her dizi erişiminin sınır içinde kaldığını, hiçbir toplama ya da çarpmanın taşmadığını, bölmelerin sıfıra yapılmadığını ve tür değişmezlerinin korunduğunu kanıtlamadan programı derlemiyor. Bu yükümlülükler `main.rt` dahil bütün crate için kanıtlandı. Kod buna uygun yazıldı: `Options` türü `1 ≤ panels < 2^32`, `Source` türü `start ≤ end ≤ 8192` değişmezini taşıyor ve dört döngü değişmezi (`rattle/proofs/Invariants.antt`) bu bilgiyi döngüler boyunca koruyor.

### K3: Dosya terminale komut gönderemez

Programın yazdığı her bayt `output.rt`'deki `Output` türünden geçiyor. Bu türün değişmezi `Clean bytes`: çıktı, hexyl'in beş sabit renk kodundan ve satır sonu dışında hiçbir ASCII kontrol baytı (0–31 ve 127) taşımayan parçalardan oluşuyor. `Output`'un baytlarına yalnızca kendi yöntemleri dokunabildiği için değişmez bir kez, türün üzerinde kanıtlanıyor; `render.rt`'nin her çağrısında yazılan parçanın güvenli olduğu ayrıca kanıtlandı. Sonuç: renk kodları çıkarıldığında çıktıda satır sonu dışında kontrol baytı yok, yani gösterilen bir dosya terminale komut gönderemiyor.

### K1: Çıktı tanıma eşit

`specs/Lib.antt` içindeki `render`, hexyl'in bir bayt dizisi için yazdığı çıktının optimize edilmemiş, satır satır okunabilir tanımı: üst kenarlık, tam satırlar (kısaltma durumuyla birlikte), kalan baytların satırı ya da "No content" ve alt kenarlık. Çekirdek fonksiyon `render_bytes` için şu kanıtlandı:

> `out.new ≡ out.old ++ specs.render options.color options.border options.position options.characters options.panels options.squeeze position input.now`

`render_bytes`, programın satır satır kullandığı fonksiyonların (`push_header`, `push_full_line`, `push_end`) aynısını bellekteki bir dilim üzerinde çağırıyor ve bu fonksiyonların her birinin de kendi sözleşmesi var.

Tanımın gerçekten hexyl'i anlattığı `rattle/proofs/Examples.antt` içindeki örneklerle denetleniyor: 7'si elle hesaplandı, 6'sının sağ tarafı hexyl'in aynı seçenekler ve baytlarla verdiği gerçek çıktı. Bunlar derlemede iki tarafı hesaplanarak denetleniyor.

### K2: Hiçbir bayt kaybolmaz

`specs/Lib.antt` içinde iki okuyucu tanımlı: `decode` ve `decode_squeezed`. Bunlar yalnızca kanıt için var; programda böyle bir komut yok. İkisi de çıktının metnini soldan okuyup baytları geri çıkarıyor: kenarlıkları ve konum sütununu uzunluklarıyla atlıyor, onaltılık hücreleri okuyor, renk kodlarını tanıyor.

**K2a**, kısaltma kapalıyken (`-v`), renk, kenarlık, konum sütunu, karakter sütunu, panel sayısı ve başlangıç konumunun her değeri için:

> `decode color border shown characters panels position (render color border shown characters panels false position input) ≡ input`

**K2b**, kısaltma açık ve konum sütunu görünürken, konum ve girdi uzunluğu 2^64'ün altındayken:

> `decode_squeezed color border characters panels position (render color border true characters panels true position input) ≡ input`

`decode_squeezed`, `*` satırından sonra kaç baytın atlandığını bir sonraki satırın konumundan hesaplıyor; konumlar 2^64'te başa döndüğü için fark 2^64'e göre alınıyor. Konum sütunu gizli ve kısaltma açıkken bu bilgi çıktıda yok: hexyl 16 ve 24 sıfır baytına aynı çıktıyı veriyor. Bu yüzden o durum teoremin dışında; bunun kanıtı [experiments.md](experiments.md) dosyasındaki S5 deneyinde.

`Examples.antt` içinde `decode` için 7, `decode_squeezed` için 7 gidiş-dönüş örneği daha var: boş girdi, 2^32'yi geçen konum, kontrol baytları, satır ortasında biten tekrar, 2^64'te başa dönen konum gibi.

## Kanıtlanmayan

- **Okuma ve yazma katmanı.** `main.rt`'deki `run`'ın dosyadan ya da standart girdiden okuduğu, `--skip` ve `--length`'in seçtiği dilim ve standart çıktıya yazılanın `render`'a eşit olduğu kanıtlanmadı. Rattle'ın standart kütüphanesinde dosyadan okuma sözleşmesiz bir yoldan geçiyor; kanıt için bütün okuma ve yazmayı Rattle'ın günlüklü sistem çağrılarına taşımak, okuma tamponu için bir model kurmak ve argüman ayrıştırmanın tanımını yazmak gerekiyor. Bu katman testle doğrulanıyor: [comparison.md](comparison.md) dosyasındaki 101.196 durumda hexyl'le bayt bayt aynı çıktı.
- **Komut satırı ayrıştırması ve hata iletileri.**
- **Rattle derleyicisinin kendisi.** Kanıt, derleyicinin ön ucunun ürettiği ara gösterim üzerine kurulu; ön uç ve derleyicinin geri kalanı güvenilir kabul ediliyor.

## Kanıtın maliyeti

Kanıtların hepsi Claude Duet ile, proje sahibinden yardım alınmadan yazıldı. Maliyet, her teoremin başında ve sonunda Claude Duet kullanım sayfasından okunan yuvarlanmış dolar değerlerinin farkı; bu yüzden yaklaşık. Aynı saatlerde başka Duet işleri de çalışmış olabilir. Okumalar `results/proof-cost.csv` dosyasında.

| Teorem | Yaklaşık maliyet | Kanıtlı derleme sayısı | En çok neye takıldı |
|---|---|---|---|
| K0 | 2 $ | 4 | Döngülerin, değiştirdikleri yapının tür değişmezini kendiliğinden taşımaması |
| K3 | 3 $ | 3 | Rattle'ın ürettiği değişmez türünün adının ve biçiminin belgede yazmaması |
| K1 | 11 $ | 13 | Yakıtla tanımlanmış bir tanımın döngü adımında kendiliğinden açılmaması; iç içe dallanmalar |
| K2a | 5 $ | 3 | Takılmadı; uzun eşitlik zincirleri bir betikle üretildi |
| K2b | 8 $ | 5 | Yalnızca dilin kuralları: adların görünürlüğü ve tanımların açılması |
| **Toplam** | **yaklaşık 29 $** | **28** | |

Kanıt altyapısı (Bazel iş akışı, önbellek) yaklaşık 4 $ daha tuttu.

Kanıt dosyalarının gerçekten denetlendiğini görmek için iki kez bilerek hata eklendi ve derleme ikisinde de tam orada durdu: K1'de yanlış yazılmış bir örnek (`hex 171 ≡ [97, 99]`), K2a ve K2b'de doğru olmayan birer önsav. İkisi de sonra geri alındı.

## Satır sayıları

Boş satırlar ve yorumlar sayılmadı. Sayım `bench/count_lines.py` ile yapıldı; çıktısı `results/line-counts.txt` dosyasında.

| | Satır |
|---|---|
| Kod (`rattle/src/`, sözleşmeler hariç) | 997 |
| Sözleşmeler (`requires`, `ensures`, tür değişmezleri) | 107 |
| Tanımlar (`rattle/specs/Lib.antt`) | 289 |
| Kanıtlar ve örnekler (`rattle/proofs/`) | 1.220 |

Kanıtların en büyüğü K2b'nin `Squeezed.antt` dosyası (641 satır), sonra K2a'nın `Decode.antt` dosyası (308 satır). Uzun eşitlik zincirlerinin çoğu küçük Python betikleriyle üretildi.
