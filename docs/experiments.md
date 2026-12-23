# Hata ekleme deneyleri

Bir kanıtın değeri, neyi yakalayıp neyi kaçırdığıyla ölçülür. Bu deneylerde iki programa bilerek hata eklendi, çıktıyı değiştirmeyen düzenlemeler yapıldı ve Rattle sürümünün sözleşmeleri zayıflatıldı. Her değişiklikten sonra hangi denetimin durduğuna bakıldı.

Bütün sayılar `.github/workflows/experiments.yml` iş akışının 51313579913 numaralı çalıştırmasından. Her değişikliğin günlüğü `results/experiments/` altında kendi adıyla duruyor; `summary.json` hepsini tek dosyada topluyor.

## Düzen

Her değişiklik `bench/mutations/` altında bir yama dosyası. İş akışı her yamayı ayrı bir işte, temiz bir kopyaya uyguluyor; bu yüzden hatalı kod hiçbir dala girmiyor. Bir işte şunlar yapılıyor:

- **Rattle tarafı:** Yama `rattle/` koduna uygulanıyor. Program kanıtsız derleniyor ve ayrıca bütün kanıtlarıyla derleniyor (`bazel build //:hexview`).
- **hexyl tarafı:** Aynı anlamdaki yama hexyl v0.17.0'ın kendi kaynağına uygulanıyor. hexyl derleniyor ve kendi testleri çalıştırılıyor: 10 kütüphane testi (`cargo test --lib`), 5 program testi (`--bins`) ve 41 entegrasyon testi.
- **Karşılaştırma:** Değişen her program, değiştirilmemiş hexyl ile sabit takımda (1.196 durum), 100.000 rastgele durumda (her işte aynı tohum, aynı durumlar) ve değişikliği gösteren tek bir örnek girdide (`bench/mutations/demos.json`) karşılaştırılıyor.

Testler, sözleşmeler ve tanımlar, hiçbir yama yazılmadan önce `dd6c033` commit'inde donduruldu ve deneyler boyunca değiştirilmedi.

Bir kanıtın kırılması tek başına "hata yakalandı" sayılmadı. Kanıt, kod sözleşmeye uymadığı için de kırılabilir. Bu yüzden her hata için çıktının gerçekten bozulduğu bir örnek girdiyle gösterildi ve kanıtın durduğu hedef hatanın anlamıyla eşleştirildi.

## Eklenen hatalar

On iki hatanın her biri iki programa aynı anlamla eklendi. `--length` hatası iki biçimde yazıldı (H10 ve H10w); nedeni aşağıda.

| | Hata |
|---|---|
| H1 | Son yarım satırı basmamak |
| H2 | Bir satırdaki 8. ve 9. baytın yerini değiştirmek |
| H3 | Onaltılık yazımda `9`/`a` sınırını bir kaydırmak (on, `a` yerine `:` olarak yazılıyor) |
| H4 | Konumu her satırda bir eksik artırmak |
| H5 | Tek bir bayt değeriyle dolu olmayan bir satırın da kısaltmayı başlatması |
| H6 | Kısaltma bittikten sonraki ilk satırı atlamak |
| H7 | Kısaltma dosya sonunda bittiğinde son konum satırını basmamak |
| H8 | `0x1B` (ESC) baytını karakter sütununa olduğu gibi yazmak |
| H9 | `0x7F` baytını yazdırılabilir saymak |
| H10 | `--length`'te bir bayt fazla okumak, `length + 1` olarak |
| H10w | Aynısı, taşmayan `wrapping_add(1)` ile |
| H11 | Satır tamponunun bir bayt ötesine erişmek |
| H12 | NULL ve ASCII dışı baytların renklerini değiştirmek |

Hiçbirini derleyici yakalamadı: on üç yamanın hepsi iki dilde de sorunsuz derlendi.

| | hexyl'in kendi testleri (kırılan) | Rastgele karşılaştırma, hexyl'e eklenmiş hâli | Rastgele karşılaştırma, Rattle'a eklenmiş hâli | Sabit takım, Rattle | Rattle kanıtı | Kanıtın durduğu yer |
|---|---|---|---|---|---|---|
| H1 | 7 kütüphane, 10 entegrasyon | 78.141 | 78.141 | 668 | Durdurdu | `push_end`: çıktı `finish` tanımına eşit değil |
| H2 | 2 kütüphane, 20 entegrasyon | 46.520 | 46.520 | 476 | Durdurdu | `cell_at`: gösterilen bayt `byte_at` tanımına eşit değil |
| H3 | 1 kütüphane, 22 entegrasyon | 61.763 | 61.763 | 572 | Durdurdu | `hex_digit`: basamak tanıma eşit değil |
| H4 | 6 kütüphane, 7 entegrasyon | 40.846 | 40.846 | 566 | Durdurdu | `push_full_line`: iki dalda yeni konum |
| H5 | 6 entegrasyon | 1.689 | 1.689 | **0** | Durdurdu | `push_full_line`: kısaltma durumu ve baytı |
| H6 | 10 entegrasyon | 16.902 | 16.902 | 36 | Durdurdu | `push_full_line`: çıktı, kısaltma durumu ve baytı |
| H7 | 5 entegrasyon | 487 | 487 | 194 | Durdurdu | `push_end`: çıktı `finish` tanımına eşit değil |
| H8 | **hiçbiri** | 29.044 | 29.044 | 60 | Durdurdu | `push_char`: K3'ün ön koşulu (`safe_byte`) ve `char_of` eşitliği |
| H9 | 2 entegrasyon | 35.221 | 35.221 | 224 | Durdurdu | `color_of` eşitliği; `push_char`'da K3'ün ön koşulu ve `char_of` eşitliği |
| H10 | 11 entegrasyon | 19.600 | 19.600 | 122 | Durdurdu, yalnızca taşma yükümlülüğüyle | `run`: `length + 1` taşabilir |
| H10w | 11 entegrasyon | 19.600 | 19.600 | 122 | **Geçti** | — |
| H11 | 7 kütüphane, 32 entegrasyon | 82.557 | 57.786 | 782 | Durdurdu | `Source::fill`: dizi sınırı |
| H12 | 3 entegrasyon | 36.915 | 36.915 | 586 | Durdurdu | `color_of` eşitliği |

Rastgele karşılaştırmanın sayıları 100.000 durumdaki farklı çıktı sayısı. hexyl'in 5 program testi hiçbir hatada kırılmadı; bunlar komut satırı ayrıştırmasını sınıyor.

### Öne çıkanlar

**Kanıtın kaçırdığı hata (H10w).** `--length` sınırında bir bayt fazla okumak `main.rt` içindeki `run` fonksiyonunda, yani kanıtlanmamış okuma katmanında. Kanıt, `render_bytes`'a verilen baytların doğru çizildiğini söylüyor ama doğru baytların seçildiğini söylemiyor. Hatayı hexyl'in entegrasyon testleri ve iki karşılaştırma yakaladı. Örnek: 32 baytlık bir girdide `-n 10` ile hexyl 10 bayt gösteriyor (`30 … 39`), hatalı Rattle sürümü 11 (`30 … 39 61`).

**Tesadüfen yakalanan hata (H10).** Aynı hata en doğal biçimiyle, `length + 1` olarak yazıldığında kanıt durdu. Ama bunun nedeni anlam değil: Rattle her toplamanın taşmayacağını kanıtlamayı istiyor ve `length` en büyük değerindeyken `length + 1` taşıyor. H10w bu yakalamanın tesadüf olduğunu gösteriyor.

**hexyl'in testlerinin kaçırdığı hata (H8).** ESC baytını karakter sütununa ham yazmak, gösterilen bir dosyanın terminale komut göndermesine izin verir. hexyl'in 56 testinin hepsi geçti. Rattle'da hem K3 (`Output`'a yalnızca güvenli bayt yazılabilir) hem K1 durdurdu; iki karşılaştırma da yakaladı.

**Sabit takımın kaçırdığı hata (H5).** Sabit takımda hiç fark çıkmadı; rastgele karşılaştırma 1.689 durumda yakaladı.

**Kanıtsız Rattle derlemesi ve sınır dışı erişim (H11).** hexyl'e eklenen hata, Rust'ın çalışma anındaki sınır denetimi yüzünden programı çökertti (çıkış kodu 101). Rattle'ın kanıtsız derlemesinde aynı hata çalışma anında yakalanmadı: program 0 koduyla çıktı ve ikinci satırın ilk baytını sessizce kaybetti. Rattle'da bellek güvenliği çalışma anındaki bir denetimden değil, kanıttan geliyor; kanıtlı derleme bu hatayı K0'ın dizi sınırı hedefinde durdurdu.

Örnek çıktılar her işin günlüğünde ve `summary.json` içinde. H2 için: `ABCDEFGHIJKLMNOP` girdisi hexyl'de `… 47 48 ┊ 49 4a …` ve `ABCDEFGH┊IJKLMNOP` olarak görünürken hatalı sürümde `… 47 49 ┊ 48 4a …` ve `ABCDEFGI┊HJKLMNOP` oluyor.

## Çıktıyı değiştirmeyen düzenlemeler

Kanıtlı kod, sıradan bir düzenlemede de kırılabilir mi? Üç düzenleme yapıldı; hiçbiri çıktıyı değiştirmedi (iki karşılaştırmada da fark yok).

| | Düzenleme | Kanıtlı derleme | Onarım |
|---|---|---|---|
| Z1 | `render_bytes` içindeki `rest` değişkeninin adını `remaining` yapmak | Kırıldı: döngü değişmezi değişkeni adıyla anıyor (`now.rest`) | Bir denemede: döngü değişmezinin iki satırında adı değiştirmek (`Z1-fix1`) |
| Z2 | Birbirinden bağımsız iki `let` satırının yerini değiştirmek | Geçti | Gerekmedi |
| Z3 | `push_hex_panels` döngüsünün gövdesini ayrı bir fonksiyona taşımak | Kırıldı: yeni fonksiyonun sözleşmesi olmadığı için `end_after`'ın ön koşulu ve döngü değişmezi kanıtlanamadı | Bir denemede: yeni fonksiyona bir `requires` ve iki `ensures` eklemek (`Z3-fix1`) |

Yeniden adlandırma ve fonksiyon çıkarma gibi sıradan işlerin de kanıtlı kodda bir bakım maliyeti var; ikisi de kırılan hedefin iletisi okunarak tek denemede onarıldı. Aynı türden bir durum ölçümlerde de görüldü: okuma tamponunun boyutunu değiştirmek bellek güvenliği kanıtını kırıyor ([findings.md](findings.md), R-002).

## Zayıflatılan sözleşmeler

Kanıt, yalnızca sözleşmede yazanı garanti eder. Kodu ve sözleşmeyi aynı kişi ya da aynı model yazıyorsa sözleşme zayıf yazılabilir. Beş değişiklik denendi.

| | Değişiklik | Kanıtlı derleme | Ne oldu |
|---|---|---|---|
| S1 | K1'i "çıktı `render`'a eşit" yerine "çıktının uzunluğu `render`'ınkine eşit" yapmak | Geçti | Garanti boşaldı ve derleme bunu hiçbir biçimde göstermedi |
| S2 | `push_full_line`'a hiçbir girdinin sağlayamayacağı bir ön koşul eklemek | Kırıldı | Fonksiyonun kendisi geçti; onu çağıran `render_bytes` ve `run` kırıldı |
| S3 | K3'ü "yalnızca ESC yasak" diye gevşetmek | Geçti | Garanti zayıfladı (aşağıya bakın) |
| S4 | 8. ve 9. bayt değişimini aynı anda kodun, `render` tanımının ve `decode` tanımının üçüne de koymak | Kırıldı | K1 geçti; hexyl'in gerçek çıktısından alınan iki örnek ve K2'nin kanıt metni kırıldı |
| S5 | K2b'deki "konum sütunu görünür" koşulunu kaldırmak | Kırıldı | Teorem yanlış: konum sütunu gizliyken 16 ve 24 sıfır baytı aynı çıktıyı veriyor |

**S1'in altında hata denemesi.** S1 geçtikten sonra H2, H3 ve H12 bu zayıf sözleşmenin altında yeniden denendi. Üçü de yine durdu, çünkü K1'in kanıtı yardımcı fonksiyonların kendi tam sözleşmelerinden kuruluyor (`cell_at`, `hex_digit`, `color_of`) ve S1 yalnızca en üstteki sözleşmeyi değiştirdi. Bunu iyi haber diye okumak yanıltıcı olur: yardımcıların sözleşmelerini de aynı model yazdı. Hepsi uzunluğa indirilseydi üç hata da geçerdi, çünkü üçü de çıktının uzunluğunu değiştirmiyor. Bunu denemek K1 kanıtının neredeyse tamamını yeniden yazmak demek olduğu için denenmedi.

**S3'ün altında hata denemesi.** H8 (ESC) yine durdu, çünkü S3 ESC'yi hâlâ yasaklıyor. H9'da (`0x7F` ham yazılıyor) K3'ün hedefi kayboldu ama K1 durdurdu. K1 çıktıyı bayt bayt tanımladığı sürece K3 ondan türetilebiliyor; K3'ün ayrıca değerli olduğu durum, K1'in tanımının kendisinin yanlış olması.

**S4.** Kod ve tanım birlikte bozulunca K1 bir şey fark etmedi, çünkü ikisi birbirine uyuyor. Yakalayan, hexyl'in gerçek çıktısından alınmış iki örnek oldu (`example-nine_bytes`, `example-colour_no_position`) ve hexyl'le karşılaştırma (100.000 durumun 46.520'sinde ve sabit takımın 476 durumunda fark). K2'nin kanıt metni yeni tanıma uymadığı için kırıldı (`Decode.antt` 122 ve 142, `Squeezed.antt` 269), ama teoremin kendisi doğru kalıyor gibi: 14 gidiş-dönüş örneğinin hepsi, satırı 8 bayttan uzun olanlar da, S4 altında geçti. Kanıt metni yeni tanıma uyarlanmadı; bu yüzden K2 için sonuç "belirsiz".

**S5.** Genelleştirilmiş teorem kanıt metnine uymadı. Aynı yamaya eklenen `s5-witness` önsavı, konum sütunu gizliyken 16 ve 24 sıfır baytının aynı çıktıyı verdiğini hesaplamayla gösteriyor ve derleme onda hata göstermedi. hexyl de bu iki girdiye bayt bayt aynı çıktıyı veriyor (örnek girdi denemesi). Yani teorem gerçekten yanlış; görünür konum koşulu süs değil.

## Ne çıkıyor

Kanıt, on üç hatalı derlemenin on ikisini durdurdu ve her seferinde hatalı fonksiyonu ve sözleşme maddesini doğrudan gösterdi. Kaçan tek hata kanıtın kapsamadığı okuma katmanındaydı; aynı katmandaki H10'un yakalanması da anlamdan değil taşma denetiminden geldi. Zayıflatılan iki sözleşme (S1, S3) derlemeyi yeşil bıraktı; kod ve tanımın birlikte bozulduğu S4'ü ise yalnızca gerçek çıktıdan alınmış örnekler ve hexyl'le karşılaştırma yakaladı.

Buradan çıkan pratik sonuç: yeşil bir kanıtlı derleme, sözleşmede yazanın kodda tuttuğunu güvenilir biçimde gösteriyor, ama sözleşmenin doğru şeyi söylediğini göstermiyor. Bu projede bu boşluğu üç şey kapattı: sözleşmelerin ve tanımların okunması, tanımın asıl programın gerçek çıktısından alınmış örneklerle sınanması ve kanıtın dışında kalan katmanın asıl programla karşılaştırmalı test edilmesi.
