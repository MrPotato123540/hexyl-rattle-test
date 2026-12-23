# hexyl ile Rattle sürümünün karşılaştırması

Bu belgedeki bütün sayılar, iki programın bu depodaki iş akışlarında kaynaktan yeniden derlenmesiyle alındı. Ham çıktılar `results/` altında; her tablonun altında hangi dosyadan geldiği yazıyor.

**Karşılaştırılanlar**

- **hexyl** v0.17.0, commit `8eb6d4771ce1ec7af65d06bd335457783b77d557`, kendi `release` profiliyle (`lto = true`, `codegen-units = 1`) derlendi. Hız ölçümünde aynı profilin taşma denetimi açık bir kopyası da var.
- **Rattle sürümü**, bu depodaki `rattle/` kodu. İki biçimde derlendi:
  - **Kanıtsız**: `rattle build --unproved`, geliştirme sırasında kullanılan hızlı derleme. Hiçbir kanıtı denetlemiyor.
  - **Kanıtlı**: `bazel build //:hexview`, bütün kanıtları denetleyip en hızlı kodu (O3) üreten derleme.

Rattle derleyicisi `anthropics/rattle` commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`'ten bu depoda kaynaktan derlendi; nasıl derlendiği [building-rattle.md](building-rattle.md) dosyasında.

**Makine:** GitHub Actions `ubuntu-24.04` (4 çekirdek, yaklaşık 15 GiB bellek), rustc 1.100.1. Paylaşımlı makineler olduğu için her tablonun ölçümleri aynı makinede, sırayla yapıldı; farklı tablolar farklı makinelerde olabilir. Zamanlamalar kaynaktan derlenmiş hyperfine 1.19.0 ile, bir ısınma turundan sonra 10 ölçümle alındı. Tablolardaki sayı ortanca, parantez içi en küçük ve en büyük değer.

## Çıktı aynı mı?

Evet. İki program, `bench/compare.py` ile standart çıktı ve çıkış kodu bayt bayt karşılaştırılarak çalıştırıldı.

| Takım | Durum | Farklı çıktı |
|---|---|---|
| Sabit takım: `tests/inputs/` altındaki 26 girdi, 23 seçenek kümesi, dosyadan ve standart girdiden | 1.196 | 0 |
| Rastgele: 100.000 rastgele girdi ve seçenek kümesi (tohum 20261222) | 100.000 | 0 |

Aynı iş akışı hexyl'i hexyl'le de karşılaştırıyor; orada da iki takımda fark çıkmadı, yani test düzeni kendiliğinden fark üretmiyor. Test düzeninin gerçek farkları yakaladığını hata deneyleri gösteriyor ([experiments.md](experiments.md)). Desteklenen seçenekler [spec.md](spec.md) dosyasında.

*Ham çıktı: `results/compare/run-51313579915.log`.*

## Hız

100 MB'lık üç dosya, `--panels 2 --color always`, çıktı `/dev/null`'a. Her dosyada üç programın bütün çıktısı ayrıca karşılaştırıldı ve aynı çıktı.

| Dosya | hexyl | hexyl, taşma denetimi açık | Rattle, kanıtlı |
|---|---|---|---|
| Sıfırlar | 0,043 s (0,043–0,043) | 0,048 s (0,047–0,048) | 0,186 s (0,179–0,190) |
| Rastgele baytlar | 4,002 s (3,957–4,046) | 4,015 s (3,995–4,036) | 2,073 s (2,068–2,084) |
| Metin | 2,540 s (2,496–2,619) | 2,480 s (2,467–2,500) | 1,333 s (1,327–1,341) |

Rastgele baytlarda Rattle sürümü saniyede yaklaşık 48 MB, hexyl yaklaşık 25 MB işliyor; metinde 75 MB'a karşı 39 MB. Sıfırlarla dolu dosyada ise tersine hexyl dört kattan fazla hızlı. Bu dosyada hexyl ilk satırdan sonra hiçbir şey yazmıyor (tekrarlanan satırlar tek bir `*` satırına iniyor) ve hexyl tekrarı sekiz baytlık sözcükler hâlinde karşılaştırırken Rattle sürümü bayt bayt karşılaştırıyor.

Bu fark yalnızca derleyiciye bağlanamaz. İki program aynı çıktıyı veriyor ama aynı biçimde yazılmadı: hexyl her bayt için önceden hazırlanmış metin tablolarından okuyor ve `BufWriter` üzerinden yazıyor, Rattle sürümü her baytı doğrudan bir tampona işliyor. hexyl ayrıca Rattle sürümünün desteklemediği seçenekleri de taşıyor. Taşma denetimi hexyl'in hızını ölçülebilir biçimde değiştirmedi.

*Ham çıktı: `results/measurements/speed-run51313579779.log`.*

## Dosya boyutu ve bellek

| | Dosya | Sembolleri soyulmuş | En yüksek bellek (sıfır / rastgele / metin) |
|---|---|---|---|
| hexyl | 1.307.608 B | 1.068.072 B | 2.900 / 2.866 / 2.876 KiB |
| hexyl, taşma denetimi açık | 1.298.552 B | 1.058.784 B | 2.876 / 2.844 / 2.860 KiB |
| Rattle, kanıtlı | 147.432 B | 133.496 B | 264 / 264 / 264 KiB |

Bellek, GNU time'ın verdiği en yüksek yerleşik bellek (`%M`), 10 çalıştırmanın ortancası. GNU time aynı makinede `true` için 1.324 KiB gösterdi; bu, C kütüphanesine bağlı en küçük bir programın değeri. Rattle'ın Bazel kuralları, yabancı kod çağırmayan bir programı C kütüphanesi olmadan başlatıyor; Rattle sürümünün değerinin hexyl'inkinin onda biri kadar olmasının büyük kısmı buradan geliyor olmalı. hexyl'in boyutunda clap (komut satırı ayrıştırıcısı) ve Rattle sürümünde olmayan özellikler de var.

*Ham çıktı: `results/measurements/speed-run51313579779.log`.*

## Derleme süresi

Hata ayıklama derlemesi, önceki her şey silindikten sonra:

| | Süre |
|---|---|
| hexyl, bağımlılıklarıyla, hata ayıklama bilgisi açık | 5,836 s (5,725–5,905) |
| hexyl, bağımlılıklarıyla, hata ayıklama bilgisi kapalı | 5,321 s (5,262–5,399) |
| hexyl, yalnızca kendi crate'i, hata ayıklama bilgisi açık | 0,774 s (0,767–0,783) |
| hexyl, yalnızca kendi crate'i, hata ayıklama bilgisi kapalı | 0,608 s (0,601–0,612) |
| Rattle'ın standart kütüphanesinin kodu (`bazel clean` sonrası) | 7,477 s (7,019–8,552) |
| Rattle sürümü, yalnızca kendi crate'i, kanıtsız | 0,021 s (0,019–0,022) |
| Rattle sürümü, kanıtlı, Bazel önbelleği boşken (standart kütüphanenin kanıtları dahil, tek ölçüm) | 628 s |

Yalnızca kendi crate'leri karşılaştırıldığında Rattle'ın kanıtsız derlemesi hexyl'inkinden 30 ile 38 kat hızlı. Rattle'ın standart kütüphanesi ilk derlemede bir kez kanıtlanıyor ve sonra önbellekten geliyor.

*Ham çıktılar: `results/measurements/builds-run51313579779.log`, `results/proofs/prove-run51313579956.log`.*

## Tek satırlık bir değişiklikten sonra

Üç tür değişiklik iki programda da aynı biçimde yapıldı: bir sabitin değeri, bir fonksiyonun gövdesi ve bir fonksiyonun imzası (yeni, kullanılmayan bir parametre ve çağrı yerleri). Her ölçümde değer değiştirildi, böylece hiçbir araç önceki sonucu yeniden kullanamadı. Değişikliklerin yeri ve biçimi `bench/edit.py` dosyasında. Kanıtsız derlemenin son çıktısı her türden sonra 26 test girdisinde hexyl'le karşılaştırıldı ve aynı çıktı.

| | Sabit | Gövde | İmza |
|---|---|---|---|
| hexyl (`cargo build`) | 0,786 s | 0,785 s | 0,781 s |
| Rattle, kanıtsız | 0,020 s | 0,020 s | 0,020 s |
| Rattle, bütün kanıtlar yeniden denetlenerek | 13,68 s (13,45–13,83) | 13,67 s (13,40–14,06) | 13,62 s (13,37–13,94) |

Kanıtsız Rattle derlemesi her değişiklikte 100 ms'nin çok altında kalıyor. Kanıtlı derleme ise crate'in bütün kanıtlarını yeniden denetlediği için değişikliğin türünden bağımsız olarak yaklaşık 14 saniye sürüyor.

İlk denemede sabit olarak okuma tamponunun boyutu `CHUNK` seçilmişti. Onu küçültmek çıktıyı değiştirmediği hâlde bellek güvenliği kanıtını kırdı, çünkü bir tür değişmezi tampon boyutunu sabitin adıyla değil `8192` sayısıyla anıyor ([findings.md](findings.md), R-002). Ölçümde bu yüzden `--skip` ve `--length`'in kabul ettiği en büyük sayı değiştirildi.

*Ham çıktılar: `results/measurements/builds-run51313579779.log`, `results/measurements/proofs-run51313579779.log`.*

## Kod büyüklüğü

Boş satırlar ve yorumlar sayılmadı. Sayım `bench/count_lines.py` ile yapıldı; çıktısı `results/line-counts.txt` dosyasında.

| | Satır |
|---|---|
| hexyl: `src/lib.rs` (testlerden önce), `src/main.rs`, `src/input.rs`, `src/colors.rs` | 1.584 |
| Rattle sürümü: `rattle/src/`, sözleşmeler hariç | 997 |
| Rattle sürümünün sözleşmeleri, tanımları ve kanıtları | 1.616 |

hexyl'in kodu Rattle sürümünün desteklemediği seçenekleri (başka tabanlar ve karakter tabloları, gruplama, bayt sırası, C dizisi biçiminde çıktı) ve clap'in yapılandırmasını da taşıdığı için bu karşılaştırma kaba bir ölçü. Kanıtlarla ilgili satırların dökümü [proofs.md](proofs.md) dosyasında.
