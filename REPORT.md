# Rapor: hexyl'in bir bölümünü Rattle ile kanıtlı hâle getirmenin bedeli

**Tarih:** 2026-12-23. **Karşılaştırılan sürümler:** hexyl v0.17.0 (A, commit `8eb6d47`), aynı işi yapan Rattle sürümünün kanıtsız derlemesi (C) ve kanıtlı derlemesi (D). Rattle derleyicisi `anthropics/rattle` commit `3237c14`'ten kendi Actions çalıştırmamızda derlendi (SHA-256 `f33002fb…35747e0`). Görev tanımındaki B sürümü (bağımlılıksız Rust) proje sahibinin kararıyla çıkarıldı; onun yerine her yerde değiştirilmemiş hexyl kullanıldı (`DECISIONS.md`).

Bu rapordaki her sayı `results/raw/` altındaki bir ham çıktıdan geliyor; dosya adları her bölümde yazıyor. Maliyetler Claude Duet kullanım sayfasının yuvarlanmış dolar değerlerinden hesaplandığı için yaklaşıktır ve aynı saatlerde arka planda başka Duet işleri çalışmış olabilir.

## 1. Ana sorunun cevabı

Soru şuydu: popüler ve gerçek bir aracı kanıtlı hâle getirmek kaç dolar tutuyor ve karşılığında ne alınıyor?

hexyl'in varsayılan karakter tablosu, onaltılık taban, renk, üç kenarlık biçimi, konum sütunu, panel sayısı, kısaltma, `--skip` ve `--length` seçeneklerinden oluşan bölümü Rattle ile sıfırdan yazıldı. Bu sürüm 1.196 sabit ve 100.000 rastgele durumda hexyl'le bayt bayt aynı çıktı veriyor. Beş teorem aksiyomsuz kanıtlandı ve bütün kanıtlar yapay zekâ tarafından, proje sahibinden yardım alınmadan yazıldı.

| Teorem | Ne garanti ediyor | Yaklaşık maliyet | Kanıtlı derleme sayısı |
|---|---|---|---|
| K0 | Bellek güvenliği: dizi sınırları, taşma, bölme, dilim aralıkları, tür değişmezleri; bütün crate için | 2 $ | 4 |
| K3 | Çıktıda hexyl'in beş renk kodu dışında, satır sonu hariç hiçbir ASCII kontrol baytı yok | 3 $ | 3 |
| K1 | Çekirdeğin (`render_bytes`) çıktısı okunması kolay `render` tanımına eşit | 11 $ | 13 |
| K2a | Kısaltma kapalıyken çıktıdan girdinin her baytı geri okunabiliyor | 5 $ | 3 |
| K2b | Kısaltma açık ve konum sütunu görünürken de her bayt geri okunabiliyor | 8 $ | 5 |
| **Toplam** | | **yaklaşık 29 $**, kanıt altyapısıyla birlikte yaklaşık 33 $ | 28 |

Projenin tamamı (ortam kurulumu, derleyicinin kaynaktan derlenmesi, kanıtsız sürüm, kanıtlar, deneyler, ölçümler ve bu rapor) ölçülebildiği kadarıyla yaklaşık 86 $ kredi tuttu (15:59'daki 35 $ okumasından Aşama 5 sonundaki 121 $ okumasına; Aşama 5'in kendisi yaklaşık 11 $); Aşama 0'ın ilk yarım saati ölçülmedi. Ayrıntılar `COST.csv` dosyasında.

Karşılığında alınan şu: çekirdeğe eklenen on iki hatanın on ikisini de kanıt durdurdu ve her birinde kanıtın durduğu yer hatanın bulunduğu fonksiyonu doğrudan gösterdi. Ancak bu garanti yalnızca sözleşmesi yazılmış katman için geçerli. Okuma ve yazma yapan G/Ç katmanı kanıtlanmadı, test edildi; oraya eklenen `--length` hatası taşma yükümlülüğüne takılmayacak biçimde yazıldığında kanıttan geçti. Ayrıca sözleşme zayıflatıldığında derleme yeşil kalıyor ve garanti sessizce daralıyor. Yani yeşil derleme, sözleşmeler bir insan tarafından okunmadıkça ve kanıtsız katman testle desteklenmedikçe tek başına yeterli değil.

## 2. Kaçan hatalar, yanlış alarmlar ve zayıf sözleşme deneyi

### Kanıtın kaçırdığı hata

**H10w (`--length` sınırında bir bayt fazla okumak, taşmayan biçimde):** Kanıtlı derleme yeşil kaldı. Hata `rattle/src/main.rt` içindeki `run` fonksiyonunda, yani kanıtlanmamış G/Ç katmanında. `run`'ın ne okuduğu hakkında hiçbir sözleşme yok; K1 yalnızca `render_bytes`'a verilen dilimin doğru çizildiğini söylüyor, dilimin doğru seçildiğini söylemiyor. Hatayı hexyl'in kendi entegrasyon testleri (41 testin 11'i), rastgele karşılaştırma (100.000 durumun 19.600'ünde fark) ve sabit takım (1.196 durumun 122'sinde fark) yakaladı. Örnek: `-n 10` ile 32 baytlık bir girdide hexyl 10 bayt gösteriyor, hatalı sürüm 11 bayt (`results/raw/phase5/experiments-run51194811648/H10w.log`).

**H10 (aynı hata, en doğal biçimiyle `length + 1`):** Kanıt durdu, ama anlamı yüzünden değil: Rattle her toplamanın taşmayacağını kanıtlamayı istiyor ve `length` en büyük değerdeyken `length + 1` taşıyor (`run` içinde `overflow_add` hedefi). Bu, K0'ın yan etkisi olarak bir mantık hatasını yakalaması; H10w bu yakalamanın tesadüf olduğunu gösteriyor.

### hexyl'in testlerinin kaçırdığı hata

**H8 (`0x1B`'yi karakter sütununa ham yazmak):** hexyl'in 15 birim testi ve 41 entegrasyon testi geçti. Bu hata terminale dosyadan komut gönderilmesine yol açar. Rattle'da hem K3 (`Output::byte`'ın `safe_byte` ön koşulu) hem K1 (`char_of` ile eşitlik) durdurdu. Rastgele karşılaştırma da yakaladı.

### Sabit takımın kaçırdığı hata

**H5 (tek değerli olmayan satırların da kısaltmayı başlatması):** Sabit takımda hiç fark çıkmadı; rastgele karşılaştırma 100.000 durumun 1.689'unda yakaladı. hexyl'in entegrasyon testlerinden 6'sı kırıldı, birim testleri geçti. Kanıt `push_full_line`'ın kısaltma durumunu anlatan iki maddesinde durdu.

### Yanlış alarmlar (9.2, zararsız değişiklikler)

| No | Değişiklik | Kanıtlı derleme | Onarım |
|---|---|---|---|
| Z1 | `render_bytes`'ta `rest` değişkeninin adını `remaining` yapmak | Kırmızı: döngü değişmezi değişkeni adıyla anıyor (`now.rest`) | 1 denemede: değişmezde iki adı değiştirmek |
| Z2 | Birbirinden bağımsız iki `let` satırının yerini değiştirmek | Yeşil | Gerekmedi |
| Z3 | `push_hex_panels` döngüsünün gövdesini ayrı bir fonksiyona taşımak | Kırmızı: yeni fonksiyonun sözleşmesi olmadığı için `end_after`'ın ön koşulu ve döngü değişmezi kanıtlanamadı | 1 denemede: yeni fonksiyona bir `requires` ve iki `ensures` (11 satır) |

Üç zararsız değişiklikten ikisi kanıtı kırdı. İkisi de tek denemede onarıldı ve onarım, kırılan hedefin ne istediğini okuyunca neredeyse mekanik oldu; ikisinin maliyeti Aşama 5'in genel kredisi içinde ayrı ölçülemeyecek kadar küçük kaldı. Bundan iki sonuç çıkıyor. Birincisi, kanıtlı kodda yeniden adlandırma ve fonksiyon çıkarma gibi sıradan düzenlemelerin de bir bakım maliyeti var. İkincisi, 9.1'deki kırmızı derlemeler bu yüzden tek başına "hata yakalandı" sayılmadı: her hata için çıktının gerçekten bozulduğu bir örnek girdiyle gösterildi ve kanıtın durduğu hedef hatanın anlamıyla eşleştirildi.

Yan ölçümlerde bir yanlış alarm daha görüldü: tampon boyutu `CHUNK`'ı küçültmek çıktıyı değiştirmediği hâlde K0'ı kırdı, çünkü `Source` türünün değişmezi `8192` sayısını sabitin adı yerine doğrudan yazıyor (`results/raw/phase5/measurements-proofs-run51190412098.log`, `FINDINGS.md` R-002).

### Zayıf sözleşme deneyi (9.3)

| No | Bozulan sözleşme | Kanıtlı derleme | Sonuç |
|---|---|---|---|
| S1 | K1: "çıktı `render`'a eşit" yerine "çıktının uzunluğu `render`'ınkine eşit" | Yeşil | Garanti boşaldı ve derleme bunu hiçbir biçimde göstermedi |
| S2 | `push_full_line`'a hiçbir girdinin sağlayamayacağı bir ön koşul | Kırmızı | Fonksiyonun kendisi yeşil kaldı; onu çağıran `render_bytes` ve `run` kırıldı, beklendiği gibi |
| S3 | K3: yalnızca ESC yasak, diğer kontrol baytları serbest | Yeşil | Garanti zayıfladı, ama K1 tam olduğu için fark etmedi (aşağıya bakın) |
| S4 | 8. ve 9. bayt değişimi hem kodda hem `render`'da hem `decode`'da | Kırmızı | K1 yeşil kaldı; hexyl'in çıktısından alınmış iki örnek ve K2'nin kanıt metni kırıldı |
| S5 | K2b'deki "konum sütunu görünür" koşulunu kaldırmak | Kırmızı | Teorem yanlış: konum gizliyken 16 ve 24 sıfır baytı aynı çıktıyı veriyor; bunu hem hexyl'in kendi çıktısı hem Rattle'da hesaplamayla yazılan `s5-witness` önsavı gösteriyor |

S1 yeşil kaldıktan sonra H2, H3 ve H12 bu zayıf sözleşmenin altında yeniden denendi. Üçü de yine durduruldu, çünkü K1 kanıtı yardımcı fonksiyonların kendi tam sözleşmelerinden kuruluyor (`cell_at`, `hex_digit`, `color_of`) ve S1 yalnızca en üstteki sözleşmeyi zayıflattı. Bu iyi bir haber gibi görünse de dikkatli okunmalı: yardımcıların sözleşmelerini de aynı yapay zekâ yazdı. Bütün yardımcıların sözleşmeleri de uzunluğa indirilseydi H2, H3 ve H12'nin üçü de geçerdi, çünkü üçü de çıktının uzunluğunu değiştirmiyor. Bunu denemek K1 kanıtının neredeyse tamamını yeniden yazmak demek olduğu için denenmedi (`DECISIONS.md`).

S3'ün altında H8 ve H9 da denendi. H8 (ESC) yine hem K3'e hem K1'e takıldı, çünkü S3 ESC'yi hâlâ yasaklıyor. H9'da (`0x7F` ham yazılıyor) K3'ün ön koşul hedefi kayboldu, ama K1 durdurdu. Bu, ilginç bir sonuç: K1 bayt bayt tam bir tanım olduğu sürece K3 ondan türetilebilir; K3'ün ayrıca değerli olması, K1'in tanımının kendisinin hatalı olabileceği durumlar için.

S4 için görev tanımının istediği tablo, S1 ve S3 ile birlikte:

| | S1 | S3 | S4 |
|---|---|---|---|
| Derleme yeşil mi? | Evet | Evet | Hayır |
| Tanım örnekleri yakaladı mı? | Yakalanacak bir çıktı değişikliği yok | Yakalanacak bir çıktı değişikliği yok | Evet: hexyl'in gerçek çıktısından alınmış 13 örnekten 2'si (`example-nine_bytes`, `example-colour_no_position`) |
| K2 yakaladı mı? | Hayır | Hayır | Kanıt metni kırıldı (`Decode.antt` 122 ve 142, `Squeezed.antt` 269), ama teorem doğru kalıyor gibi: 14 `decode` örneğinin hepsi, satırı 8 bayttan uzun olanlar da, S4 altında geçti. Kanıt metni uyarlanmadı; sonuç "sonuçsuz". |
| A ile karşılaştırma yakaladı mı? | Kod değişmediği için değişecek bir şey yok | Kod değişmediği için değişecek bir şey yok | Evet: 100.000 durumun 46.520'sinde ve sabit takımın 476 durumunda fark |
| İnsan okuyunca fark edilir mi? | Evet, tek satırda `length` sözcüğü görünüyor | Zor: `safe_byte`'ın tanımı tek satır ve kısa | Zor: üç yerde aynı tutarlı değişiklik var, hiçbiri tek başına yanlış görünmüyor |

**Bu deneyin cevaplaması gereken soru:** Yapay zekâ hem kodu hem sözleşmeyi yazıyorsa yeşil derlemeye ne kadar güvenilir? Bu projenin cevabı şu: yeşil derleme, sözleşmede yazanın kodda tuttuğunu güvenilir biçimde gösteriyor; on iki hatanın on ikisi bunun sayesinde durdu. Ama sözleşmenin doğru şeyi söylediğini göstermiyor. S1 ve S3 tek satırlık değişikliklerle garantiyi boşalttı ve derleme yeşil kaldı; S4 ise kodla tanımı birlikte bozduğunda K1'i atlattı. Bu yüzden üç ek denetim şart görünüyor: sözleşmelerin ve tanımların bir insan tarafından okunması, tanımın asıl programın gerçek çıktısından alınmış örneklerle sınanması (S4'ü bunlar yakaladı) ve kanıtsız kalan katmanın asıl programla karşılaştırmalı test edilmesi (H10w'yi bu yakaladı).

## 3. İddialara kısa cevaplar

- **İ1 (debug derlemede Rust'tan 10 kat hız):** Tuttu. Yalnızca kendi crate'i sayıldığında Rattle'ın kanıtsız derlemesi 13 ms, hexyl'in debug derlemesi hata ayıklama bilgisi açıkken 493 ms, kapalıyken 385 ms; yani 30 ile 38 kat arası. Rattle'ın standart kütüphanesinin kodu `bazel clean` sonrası 4,7 s'de, hexyl'in bağımlılıklarıyla birlikte temiz derlemesi 3,6 s'de bitti.
- **İ2 (düzenlemeden çalışan dosyaya 100 ms altı):** Kanıtsız derlemede tuttu (üç tür tek satır değişiklikte ortanca 13 ms; hexyl'de 505 ms). Kanıtlı derlemede tutmadı: aynı değişikliklerden sonra kanıtların yeniden denetlenip dosyanın bağlanması ortanca 14,2 ile 14,7 s sürdü.
- **İ3 (O3 arka ucu LLVM O3 ile yarışır):** Bu program için tuttu, ama arka ucu yalıtmıyor. 100 MB rastgele dosyada D 2,08 s, hexyl 4,01 s; metin dosyasında D 1,34 s, hexyl 2,53 s; sıfır dosyasında (kısaltma devrede) D 0,184 s, hexyl 0,041 s. İki program aynı çıktıyı veriyor ama aynı algoritmayla yazılmadı, bu yüzden fark yalnızca derleyiciye bağlanamaz.
- **İ4 (çalıştırılabilir dosyanın baytlarına kadar doğrulama):** Kısmen tuttu. Kanıtlanan çekirdekteki on iki hatanın on ikisi durduruldu; kanıtlanmayan G/Ç katmanındaki bir hata ve zayıflatılan iki sözleşme yeşil derlemeden geçti. Derleyicinin kendi doğruluğu bu projede sınanamadı.
- **İ5 (modeller kanıt yazmaya yardım edebilecek):** Tuttu. Beş teoremin hepsi yapay zekâ tarafından insan yardımı olmadan, toplam yaklaşık 29 $ ve 28 kanıtlı derlemeyle yazıldı. En pahalısı K1 oldu (11 $, 13 derleme).

## 4. Yöntem, makine ve ölçüm tabloları

### Deney düzeni

Testler, sözleşmeler ve tanımlar Aşama 5 başlamadan `dd6c033` commit'inde donduruldu (`experiment-frozen` etiketi; vekil sunucu etiket göndermeye izin vermediği için GitHub'da etiket yok, `DECISIONS.md`). Her hata, zararsız değişiklik ve sözleşme bozma `bench/mutations/` altında bir yama. `.github/workflows/experiment-batch.yml` her yamayı ayrı bir Actions işinde temiz bir kopyaya uyguluyor, böylece hatalı kod hiçbir dala girmedi. Her işte şunlar yapıldı: Rattle yaması uygulanıp C (`rattle build --unproved`) ve D (`bazel build //:hexview`) derlendi; hexyl yaması hexyl'in kendi kaynağına uygulanıp derlendi ve `cargo test --lib`, `--bins` ve `--test integration_tests` çalıştırıldı; değişen her derleme değişmemiş hexyl'le sabit takımda (1.196 durum), 100.000 rastgele durumda (tohum 20261222) ve hatayı gösteren tek bir örnek girdide karşılaştırıldı. Sonuçlar iki turda alındı; raporun sayıları ikinci turdan (çalıştırma 51194811648), çünkü ilk tur kanıt hatalarının yalnızca ilk satırlarını yazdırıyordu ve S4 ile S5'in yamalarında birer yazım hatası vardı. İki turun ortak satırlarında test sürelerinin dışında bütün sayılar aynı çıktı.

### 9.1 hata ekleme tablosu

Hiçbir hatayı derleyici yakalamadı: on üç yamanın hepsi hem Rattle'da hem hexyl'de derlendi. "Birim" sütunu hexyl'in `--lib` testleri (10 test; `--bins`'in 5 testi her hatada geçti), "entegrasyon" sütunu 41 entegrasyon testi. Rastgele karşılaştırmanın sayısı 100.000 durumdaki farklı çıktı sayısı.

| No | Hata | hexyl birim | hexyl entegrasyon | Rastgele, hexyl'e eklenmiş hâli | Rastgele, Rattle'a eklenmiş hâli | Sabit takım, Rattle | Rattle kanıtı | Kanıtın durduğu hedef |
|---|---|---|---|---|---|---|---|---|
| H1 | Son yarım satırı basmamak | 7 kırık | 10 kırık | 78.141 | 78.141 | 668 | Durdurdu (K1) | `push_end`, `finish` eşitliği |
| H2 | 8. ve 9. baytın yer değiştirmesi | 2 kırık | 20 kırık | 46.520 | 46.520 | 476 | Durdurdu (K1) | `cell_at`, gösterilen baytın `byte_at` eşitliği |
| H3 | `9`/`a` sınırının bir kayması | 1 kırık | 22 kırık | 61.763 | 61.763 | 572 | Durdurdu (K1) | `hex_digit`, `specs.hex_digit` eşitliği |
| H4 | Konumun satır başına bir eksik artması | 6 kırık | 7 kırık | 40.846 | 40.846 | 566 | Durdurdu (K1) | `push_full_line`, iki dalda `next_position` eşitliği |
| H5 | Kısaltmanın tek değerli olmayan satırla başlaması | Geçti | 6 kırık | 1.689 | 1.689 | 0 | Durdurdu (K1) | `push_full_line`, kısaltma durumu ve baytı |
| H6 | Kısaltmadan sonraki ilk satırı atlamak | Geçti | 10 kırık | 16.902 | 16.902 | 36 | Durdurdu (K1) | `push_full_line`, metin, durum ve bayt |
| H7 | Kısaltma dosya sonunda bitince son konum satırını basmamak | Geçti | 5 kırık | 487 | 487 | 194 | Durdurdu (K1) | `push_end`, `finish` eşitliği |
| H8 | `0x1B`'yi karakter sütununa ham yazmak | Geçti | **Geçti** | 29.044 | 29.044 | 60 | Durdurdu (K3 ve K1) | `push_char`: `Output::byte`'ın `safe_byte` ön koşulu ve `char_of` eşitliği |
| H9 | `0x7F`'yi yazdırılabilir saymak | Geçti | 2 kırık | 35.221 | 35.221 | 224 | Durdurdu (K3 ve K1) | `color_of` eşitliği; `push_char`'da ön koşul ve `char_of` eşitliği |
| H10 | `--length`'te bir bayt fazla (`length + 1`) | Geçti | 11 kırık | 19.600 | 19.600 | 122 | Durdurdu, yalnızca K0'ın taşma yükümlülüğüyle | `run`, `overflow_add` |
| H10w | Aynısı, taşmayan `wrapping_add(1)` ile | Geçti | 11 kırık | 19.600 | 19.600 | 122 | **Kaçırdı** | — |
| H11 | Tampon sınırının bir bayt ötesine erişmek | 7 kırık | 32 kırık | 82.557 (çökme, çıkış kodu 101) | 57.786 (çökmeden, sessizce yanlış) | 782 | Durdurdu (K0) | `Source::fill`, dizi sınırı |
| H12 | NULL ve ASCII dışı baytların renklerinin değişmesi | Geçti | 3 kırık | 36.915 | 36.915 | 586 | Durdurdu (K1) | `color_of` eşitliği |

Her hatanın çıktıyı gerçekten bozduğu, `bench/mutations/demos.json`'daki örnek girdiyle gösterildi; hexyl'in ve Rattle sürümünün hatalı hâllerinin ilk farklı satırı her işin günlüğünde ve `summary.json` dosyasında. Örneğin H2'de `ABCDEFGHIJKLMNOP` girdisi hexyl'de `… 47 48 ┊ 49 4a …` ve `ABCDEFGH┊IJKLMNOP` olarak görünürken hatalı sürümde `… 47 49 ┊ 48 4a …` ve `ABCDEFGI┊HJKLMNOP` oluyor.

H11'in Rattle'daki davranışı ayrıca not edilmeli: kanıtsız derlemede tampon sınırının ötesine yazma çalışma anında yakalanmadı. Program hata vermeden 0 koduyla çıktı ve bir baytı sessizce kaybetti. hexyl'de aynı hata Rust'ın sınır denetimiyle çöktü. Yani Rattle'da bellek güvenliği çalışma anı denetiminden değil kanıttan geliyor; kanıtsız derleme bu korumayı taşımıyor (`FINDINGS.md` R-001).

Ham günlükler: `results/raw/phase5/experiments-run51194811648/` (ikinci tur) ve `results/raw/phase5/experiments-run51190412264/` (ilk tur).

### Satır sayıları (Ö3)

Boş satırlar ve yorumlar sayılmadı.

| | Satır |
|---|---|
| Rattle kodu (`rattle/src/`, sözleşmeler hariç) | 997 |
| Sözleşmeler (`requires`, `ensures`, tür değişmezleri) | 107 |
| Tanımlar (`rattle/specs/Lib.antt`) | 289 |
| Kanıtlar ve örnekler (`rattle/proofs/`) | 1.220 (K2b'nin `Squeezed.antt`'ı 641, K2a'nın `Decode.antt`'ı 308) |
| hexyl'in karşılık gelen kodu (`src/lib.rs` testlerden önce, `src/main.rs`, `src/input.rs`, `src/colors.rs`) | 1.584 |

hexyl'in kodu, Rattle sürümünün desteklemediği seçenekleri (başka tabanlar, karakter tabloları, gruplama, bayt sırası, `include` biçimi) ve komut satırı ayrıştırıcısı clap'in yapılandırmasını da taşıdığı için bu karşılaştırma yalnızca kaba bir ölçü. Yine de kanıt ve tanım satırları (1.509) kodun kendisinden (997) fazla.

### Yan ölçümler (Ö5–Ö9)

Bütün ölçümler GitHub Actions'ın `ubuntu-24.04` makinelerinde (4 çekirdek, 15 GiB bellek), her tablo tek makinede, kaynaktan derlenmiş hyperfine 1.19.0 ile bir ısınma turundan sonra 10 ölçümle yapıldı. Sayılar ortanca, parantez içinde en küçük ve en büyük değer. Ham JSON `results/raw/phase5/measurements-*-run51195127030.log` dosyalarında. İlk ölçüm turu (51190412098) iki hatalı ölçüm içerdiği için yalnızca kayıt olarak saklandı; hız ölçümleri iki turda farklı makinelere düştüğü için mutlak değerleri farklı, oranları benzer.

**Ö5, temiz debug derleme:**

| | Süre |
|---|---|
| hexyl, bağımlılıklarla, hata ayıklama bilgisi açık | 3,556 s (3,514–3,602) |
| hexyl, bağımlılıklarla, hata ayıklama bilgisi kapalı | 3,241 s (3,194–3,261) |
| hexyl, yalnızca kendi crate'i, açık | 0,493 s (0,487–0,569) |
| hexyl, yalnızca kendi crate'i, kapalı | 0,385 s (0,383–0,389) |
| Rattle standart kütüphanesinin kodu (`bazel clean` sonrası) | 4,710 s (4,418–5,223) |
| Rattle sürümü, yalnızca kendi crate'i (C) | 0,0131 s (0,0126–0,0136) |
| Rattle standart kütüphanesinin ilk kez derlenip kanıtlanması ve D'nin kanıtı, Bazel önbelleği boşken | 504 s (tek ölçüm, `experiments-run51190412264/base.log`) |

**Ö6, tek satır değişiklikten çalışan dosyaya, kanıtsız:** Üç değişiklik iki dilde de aynı türdendi: bir sabit, bir fonksiyon gövdesi ve bir fonksiyon imzası (`bench/edit.py`). Her ölçümde değer değiştirildi, böylece hiçbir araç önceki sonucu yeniden kullanamadı; her türün son derlemesinden sonra C'nin çıktısı 26 test girdisinde hexyl'inkiyle karşılaştırıldı ve aynı çıktı.

| | Sabit | Gövde | İmza |
|---|---|---|---|
| hexyl (`cargo build`) | 0,506 s | 0,505 s | 0,504 s |
| Rattle (C) | 0,0132 s | 0,0133 s | 0,0132 s |

**Ö7, tek satır değişiklikten kanıt denetiminin bitmesine kadar (D):** sabit 14,75 s (14,03–14,94), gövde 14,30 s (14,02–14,41), imza 14,22 s (14,13–14,57).

**Ö8, 100 MB dosyada hız** (`--panels 2 --color always`, çıktı `/dev/null`'a; her dosyada D'nin ve taşma denetimli hexyl'in çıktısının ilk 5 MB'ı hexyl'inkiyle aynı):

| Dosya | hexyl | hexyl, taşma denetimi açık | D |
|---|---|---|---|
| Sıfırlar | 0,041 s | 0,045 s | 0,184 s |
| Rastgele | 4,015 s (yaklaşık 25 MB/s) | 4,010 s | 2,083 s (yaklaşık 48 MB/s) |
| Metin | 2,528 s | 2,472 s | 1,337 s |

**Ö9, dosya boyutu ve en yüksek bellek** (GNU time'ın `%M` değeri, 10 çalıştırmanın ortancası; GNU time `true` için 1.324 KiB gösterdi):

| | Dosya | Soyulmuş dosya | Bellek (sıfır / rastgele / metin) |
|---|---|---|---|
| hexyl | 1.307.608 B | 1.068.072 B | 2.920 / 2.930 / 2.918 KiB |
| hexyl, taşma denetimi açık | 1.298.552 B | 1.058.784 B | 2.844 / 2.874 / 2.844 KiB |
| D | 147.432 B | 133.496 B | 264 / 264 / 264 KiB |

## 5. Önceki çalışmalarla karşılaştırma

Görev tanımında aktarıldığına göre RattleProof 11 hatanın 11'inin, weklund/rattle-bench 8 hatanın 8'inin reddedildiğini bildirmiş. Bizim sonucumuz kanıtlanan katman için bununla uyuşuyor: çekirdekteki 12 hatanın 12'si durdu. Uyuşmayan yan, kanıtlanmayan katmana eklenen hatanın geçmesi; bu, kanıtın kapsamı dışında kalanın test edilmesi gerektiğini gösteriyor ve önceki çalışmaların sayıları kapsam dışı bir katman içermiyorsa doğrudan karşılaştırılamaz. Rattle'ın 369 numaralı konusunun bildirdiği "yapay zekânın yazdığı zayıf sözleşmeler kanıttan geçiyor" gözlemi S1 ve S3'te doğrulandı. iiviie/rattle-vs-rust ve rattle-bench'in hız ve derleme süresi sonuçlarını bu raporda yeniden okumadım; bizim ölçümümüz Rattle'ın kanıtsız derlemesinin çok hızlı, kanıtlı derlemesinin ise saniyeler mertebesinde olduğunu gösteriyor. Bu çalışmaların kendi sayfaları bu rapor yazılırken yeniden kontrol edilmediği için ayrıntılı bir yan yana koyma yapılmadı.

Bildiğimiz kadarıyla bu proje, popüler bir araçla bayt bayt aynı çıktıyı, işlevsel bir "hiçbir bayt kaybolmaz" kanıtını, teorem başına dolar maliyetini ve sözleşmenin kendisini sınayan bir deneyi bir arada sunan ilk çalışma.

## 6. Tam olarak ne kanıtlandı, ne kanıtlanmadı

**Kanıtlandı:**

- K0: `hexview` crate'inin bütün fonksiyonlarında, G/Ç yapanlar dahil, Rattle'ın bellek ve aritmetik yükümlülükleri.
- K3: Programın yazacağı her baytı toplayan `Output` türünün değişmezi; renk kodları çıkarıldığında satır sonu dışında kontrol baytı yok.
- K1: Bellekteki bir dilim için `render_bytes`'ın çıktısı `specs.render` tanımına eşit.
- K2a: Kısaltma kapalıyken her renk, kenarlık, konum, karakter sütunu, panel sayısı ve başlangıç konumu için `decode(render(girdi)) = girdi`.
- K2b: Kısaltma açık ve konum sütunu görünürken, konum ve girdi uzunluğu 2^64'ün altındayken `decode_squeezed(render(girdi)) = girdi`.

**Kanıtlanmadı:**

- G/Ç katmanı: `run`'ın dosyadan ve standart girdiden okuduğu, `--skip` ve `--length`'in seçtiği dilim ve standart çıktıya yazılanın `render`'a eşit olduğu. Bu katman test edildi: 1.196 sabit ve 100.000 rastgele durumda hexyl'le aynı çıktı. Gerekçe `DECISIONS.md` dosyasında.
- Komut satırı ayrıştırması ve hata iletileri.
- K2'nin, konum sütunu gizli ve kısaltma açık durumu: S5'te gösterildiği gibi bu durumda girdi çıktıdan geri okunamıyor; bu hexyl'in kendi davranışı.
- Rattle derleyicisinin ve kaynak koddan ara gösterime çevirinin doğruluğu.

## 7. Sınırlar

Rattle bakımı yapılmayan bir araştırma ön izlemesi; kullandığımız commit'teki bilinen açıklar ve derleyicinin kaynak koddan ara gösterime çevirisi kanıtsız olarak güvenildi. Bütün sonuçlar tek bir program ve GitHub Actions'ın paylaşımlı makineleri üzerinde alındı; büyük projelerde ölçeklenme, derleyicinin kendi doğruluğu ve tek programdan bütün dile genelleme bu projenin cevaplayamayacağı sorular. Rattle sürümü hexyl'in yalnızca seçilmiş bir bölümünü kapsıyor ve hız ile boyut karşılaştırmalarında hexyl'in clap gibi bağımlılıkları ve kapsam dışı özellikleri de sayıya giriyor. Maliyetler yuvarlanmış kullanım değerlerinden hesaplandı ve aynı saatlerde başka Duet işleri de çalışmış olabilir. Hata deneyinde her hata tek bir biçimde yazıldı; H10 ile H10w'nin gösterdiği gibi aynı hatanın farklı yazımı farklı sonuç verebilir.
