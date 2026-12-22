# Kanıt günlüğü

Bu dosya her teoremin kanıt denemelerini kaydeder: kaç kez denendiği, kanıt için yazılan satırlar, geçen süre, proje sahibinden yardım alınıp alınmadığı ve nerede takılındığı. Maliyetler `COST.csv` dosyasında. Bütün kanıtlı derlemeler `.github/workflows/rattle-proved.yml` iş akışında, kendi derlediğimiz derleyiciyle yapılıyor.

## K0: Bellek güvenliği

**Sonuç:** Kanıtlandı, 2026-12-22. Çalıştırma 51152008977'de `bazel build //:hexview` bütün kanıtlar denetlenerek geçti ve hiçbir aksiyom yazdırmadı. Bu, Rattle'ın kendi yükümlülüklerinin (dizi sınırları, taşma, bölme, dilim aralıkları, tür değişmezleri) bütün crate için kanıtlandığı anlamına geliyor. Ham günlük `results/raw/phase3-K0-run51152008977.log`. Aynı commit'te kanıtsız derleme de hexyl'le karşılaştırıldı ve hiç fark çıkmadı (çalıştırma 51152008767).

**Deneme sayısı:** 4 kanıtlı derleme (bir beşincisi yeni bir commit gelince iptal edildi).

1. İlk denemede 8 fonksiyonda varsayılan taktiğin kapatamadığı hedefler kaldı: sayı ayrıştırmada bir çıkarmanın eksiye düşmeyeceği, `split_at` çağrılarının sınırları, `Source` arabelleğinde `start ≤ end`, `panels * 8` çarpımının taşmaması, konum hanelerinde `i32` kaydırma miktarları ve `index + 1`.
2. Kodu kanıta uygun hâle getirdim (davranış aynı kaldı): sınır durumları ve kodlar için bayt sabitleri, `to_be_bytes` ile konum haneleri, `Options` (1 ≤ panels < 2^32) ve `Source` (start ≤ end ≤ 8192) için tür değişmezleri, baytı tek tek okuyan `fill`, eksiye düşmeyen sayı denetimi. Kalan hedefler yalnızca döngülerin `Source` değişmezini taşımamasıydı.
3. Döngü değişmezlerini yazdım; `&mut self` değerinin `now.self.old` olarak anılması gerektiğini ve `run` için `File-ghosts` alanının verilmesi gerektiğini bu denemenin hatalarından öğrendim.
4. Geçti.

**Kanıt satırları:** `rattle/proofs/Invariants.antt` içinde 4 döngü değişmezi ve bir `File-ghosts` kaydı (yorumlar ve içe aktarmalar dışında 13 satır); `src/` içinde 2 tür değişmezi, 3 sözleşme maddesi (`read_some`, `has_more`) ve 2 `requires` (`hex_digit`, `end_after`). Elle yazılmış hiçbir kanıt terimi gerekmedi; geri kalanını varsayılan taktik (`auto`) kapattı.

**Süre:** K0 başlangıç okuması 22:34, kanıtın geçtiği çalıştırmanın bitişi 22:43, bitiş okuması 22:46 (İstanbul); yani yaklaşık 12 dakika. Kullanım K0 boyunca 78 $'dan 80 $'a çıktı, yaklaşık 2 $. Her kanıtlı derleme Actions'ta 3 ile 8 dakika sürdü; Rattle kütüphanesinin kanıtı ilk çalıştırmada yaklaşık 6 dakika tuttu, sonra önbellekten geldi.

**Yardım:** Proje sahibinden yardım alınmadı.

**Takıldığım yer:** Döngülerin, değiştirdikleri bir yapının tür değişmezini kendiliğinden taşımaması. Rattle'ın yönergesinde yazıyor, ama hata iletisinden anlaşılması bir deneme aldı.

## K3: Dosya terminale komut gönderemez

**Sonuç:** Kanıtlandı, 2026-12-22. Çalıştırma 51155295495'te bütün kanıtlar denetlenerek geçti, aksiyom yok. Ham günlük `results/raw/phase3-K3-run51155295495.log`. Aynı commit'te kanıtsız derleme hexyl'le karşılaştırıldı ve hiç fark çıkmadı (çalıştırma 51155295537).

**Ne kanıtlandı:** `specs/Lib.antt` içindeki `Clean out` tanımı, `out` dizisinin hexyl'in beş sabit renk kodundan ve satır sonu dışında hiçbir ASCII kontrol baytı (0–31 ve 127) taşımayan parçalardan oluştuğunu söylüyor. Yani renk kodları çıkarıldığında kalan baytlarda satır sonu dışında kontrol baytı yok. Program yazılacak bütün baytları `src/output.rt` içindeki `Output` türünde topluyor ve bu türün değişmezi `Clean bytes`. Değişmez yalnızca `Output`'un yöntemleri baytlara dokunabildiği için tutuyor: `text` yalnızca kontrol baytı taşımayan bir parça, `byte` yalnızca güvenli bir bayt, `code` yalnızca beş renk kodundan biri ekliyor. `render.rt`'nin her çağrısında parçanın güvenli olduğu kanıtlandı; örneğin karakter panelinde bir bayt yalnızca 0x20 ile 0x7E arasındaysa kendisi olarak yazılıyor.

**Sınır:** Kanıt, standart çıktıya verilen her arabelleğin `Clean` olduğunu gösteriyor. `write` sistem çağrısının bu baytları olduğu gibi yazdığı, görev tanımındaki G/Ç katmanına giriyor ve henüz kanıtlanmadı.

**Deneme sayısı:** 3 kanıtlı derleme.

1. İlk denemede `render.rt`'deki bütün çağrı yerlerinin koşulları varsayılan taktikle kapandı; yalnızca `Output`'un beş yönteminin değişmez hedefi kaldı.
2. Bu beş hedefe elle cevap yazdım. Değişmezin bir kayıt (`record { clean = .. }`) olarak verilmesi gerektiğini ve bir sözleşme maddesinin `.value` alanıyla anıldığını hatalardan öğrendim.
3. Geçti.

**Kanıt satırları:** `specs/Lib.antt` içinde 4 tanım (`safe_byte`, `safe_text`, `color_code`, `Clean`), `proofs/Lib.antt` içinde 5 cevap (yorumlar ve içe aktarmalar dışında 16 satır), `src/` içinde 1 tür değişmezi ve 9 sözleşme maddesi.

**Süre:** K3 başlangıç okuması 22:46, kanıtın geçtiği çalıştırmanın bitişi 23:02, bitiş okuması 23:05 (İstanbul), yaklaşık 19 dakika. Kullanım 80 $'dan 83 $'a çıktı, yaklaşık 3 $.

**Yardım:** Proje sahibinden yardım alınmadı.

**Takıldığım yer:** Üretilen değişmez türünün adının ve biçiminin belgede yazmaması; iki denemede hata iletilerinden çıkarıldı.

## K1: Çıktı, tanıma uygundur

**Sonuç:** Kanıtlandı, 2026-12-23. Çalıştırma 51169098950'de bütün kanıtlar denetlenerek geçti, aksiyom yok. Ham günlük `results/raw/phase3-K1-run51169098950.log`. Bundan önce `render.rt`'deki her fonksiyonun sözleşmesi çalıştırma 51165280662'de kanıtlanmıştı (`results/raw/phase3-K1-functions-run51165280662.log`).

**Ne kanıtlandı:** `specs/Lib.antt` içindeki `render color border shown characters panels squeeze position input`, hexyl'in seçilmiş bayt dizisi `input` için yazdığı çıktının okunması kolay, optimize edilmemiş tanımı: üst kenarlık, `lines_from` ile girdinin tam satırları (kısaltma durumuyla birlikte) ve en sonda kalan baytlar, "No content" satırı ve alt kenarlık. Çekirdek fonksiyon `render_bytes(out, options, position, input)` için şu sözleşme kanıtlandı:

> `out.new ≡ out.old ++ specs.render options.color options.border options.position options.characters options.panels options.squeeze position input.now`

`render_bytes`, `run`'ın satır satır kullandığı fonksiyonların aynısını (`push_header`, `push_full_line`, `push_end`) bellekteki bir dilim üzerinde çağırır.

**Sınır:** `run` girdiyi dosyadan parça parça okur ve aynı adım fonksiyonlarını kullanır, ama `render_bytes`'ı çağırmaz. `run`'ın standart çıktıya yazdığının `render`'a eşit olduğu, görev tanımındaki G/Ç katmanının teoremidir ve henüz kanıtlanmadı; testle doğrulandı (Aşama 2'de 101.196 durumda hexyl'le aynı).

**Tanımın sınanması:** `proofs/Examples.antt` içinde 13 örnek derlemede iki tarafı hesaplanarak denetleniyor. 7'si elle hesaplandı (`hex 171`, NUL baytının simgesi, iki konum değeri, ilk anlamlı bayt, `repeat` ve tek baytlık tam bir çıktı); 6'sının sağ tarafı hexyl v0.17.0'ın aynı seçenekler ve baytlarla verdiği gerçek çıktı (iki panel, boş girdi, sıfırlarla kısaltma, renkli ve konumsuz, ascii kenarlık, kenarlıksız `-s 5`). Tanımın boş olmadığını görmek için bir örneği bilerek yanlış yazdım; derleme o örnekte durdu (çalıştırma 51170141402, `results/raw/phase3-K1-wrong-example-run51170141402.log`), sonra geri aldım.

**Deneme sayısı:** 13 kanıtlı derleme (yanlış örnek denemesi hariç).

1. İlk üç deneme, `Output`'a bir model ekleyince bozulan K3 cevaplarını onarmaya gitti; alan adları hata iletilerinden okundu.
2. Sonra yaprak fonksiyonların (onaltılık basamak, renk, hücre, panel sonu) sözleşmeleri tek seferde geçti.
3. Satır, kenarlık, konum ve kısaltma adımlarının sözleşmeleri eklendi. Hücre döngüleri, her döngü adımında tanımın bir adım açılmasını gerektirdi; bunun için "yakıt" biçimindeki tanımların (`hex_from`, `char_from`, `hex_of_from`, `filled_from`) birer adım ve bitiş önsavı yazıldı ve her hücrenin türü tek bir fonksiyona (`cell_at`) toplandı.
4. Kenarlık ve "No content" satırları, birçok dallanma iç içe olduğunda taktikle kapanmadı. Her biri tek dallı yardımcı fonksiyonlara bölününce geçti.
5. Tüm çıktı için `lines_from`'un bir adım ve bitiş önsavı (`lines_from-step`, `lines_from-end`) elle yazıldı; `render_bytes`'ın döngü değişmezi "şimdiye kadar yazılan ++ kalan girdinin tanımı ≡ baştaki ++ bütün tanım" biçiminde. Son iki deneme örnek dosyasının modül olarak bildirilmesine gitti.

**Kanıt satırları:** `proofs/Lib.antt` içinde K1 için 12 önsav (yorumlar hariç 89 satır, ikisi `lines_from` için elle yazılmış eşitlik zincirleri), `proofs/Invariants.antt` içinde 8 döngü değişmezi (yaklaşık 50 satır), `specs/Lib.antt` içinde tanımlar, `src/render.rt` içinde sözleşmeler. Geri kalan hedefleri varsayılan taktik kapattı.

**Süre:** K1 başlangıç okuması 23:05, kanıtın geçtiği çalıştırmanın bitişi 00:05, bitiş okuması 00:08 (İstanbul), yaklaşık 63 dakika. Kullanım 83 $'dan 94 $'a çıktı, yaklaşık 11 $.

**Yardım:** Proje sahibinden yardım alınmadı. Rattle'ın sabitlenmiş commit'teki kaynağını (kütüphane önsavlarının adları, `tests/programs` örnekleri) okumak için indirdim; çalıştırılan bir şey yok.

**Takıldığım yer:** Yakıtla tanımlanmış bir tanımın döngü adımında kendiliğinden açılmaması. `width - index` biçimindeki yakıtı `suc (...)` biçimine çeviren küçük önsavlar gerekti.

## K2a: Bayt kaybolmaz (kısaltma kapalı)

**Sonuç:** Kanıtlandı, 2026-12-23. Çalıştırma 51176176454'te bütün kanıtlar denetlenerek geçti, aksiyom yok. Ham günlük `results/raw/phase3-K2a-run51176176454.log`. Aynı commit'te kanıtsız derleme hexyl'le karşılaştırıldı ve fark çıkmadı (çalıştırma 51176176430).

**Ne kanıtlandı:** `proofs/Decode.antt` içindeki `k2a` teoremi:

> `decode color border shown characters panels position (render color border shown characters panels false position input) ≡ input`

Koşulları: `1 ≤ panels` (programın `Options` değişmezi bunu zaten sağlıyor) ve `input`'un her öğesinin bir bayt olması (`all_bytes input ≡ true`). `false`, kısaltmanın kapalı olduğu (`-v`) anlamına geliyor. `input`, `--skip` ve `--length` uygulandıktan sonra kalan bayttır (`specs/Lib.antt` içinde `selected`); `position` da `render`'ın aldığı ilk konumdur. Renk, kenarlık türü, konum sütunu, karakter paneli ve panel sayısının bütün değerleri için geçerli.

**`decode` nasıl okuyor:** `specs/Lib.antt` içinde, yalnızca kanıt için bir tanım; programda böyle bir komut yok. Kenarlıkları uzunluklarıyla atlıyor. Her satırda konum sütununu, o satırın konumundan hesaplanan uzunluğuyla atlıyor; sonra onaltılık hücreleri soldan okuyor: bir hücre boşlukla başlıyor, ardından ya bir renk kodu (ESC ile başlayan 5 bayt) ya da iki onaltılık basamak geliyor; üç boşluk boş hücre demek ve satırın baytlarının bittiğini gösteriyor. Okunan her hücre ve satır, okunan bayt ve renk durumuyla yeniden hesaplanan uzunluğu kadar atlanıyor. Boş girdinin "No content" satırı, ilk baytı │ olup 4. ve 5. baytları boşluk (konum sütunu varken) ya da " N" (yokken) olan tek satır olduğu için ayırt ediliyor; bir veri satırında bu konumlarda renk kodu ya da onaltılık basamak bulunduğu kanıtın bir parçası.

**Tanımın sınanması:** `proofs/Examples.antt` içinde 7 örnek, `render`'ın çıktısını `decode`'a verip girdiyi geri aldı (renkli iki panel, kenarlıksız tek panel ve `-s 5`, iki boş girdi, tam bir satır, ascii kenarlık ve 2³² sınırını geçen konum, kontrol baytları). Kanıt dosyasının gerçekten denetlendiğini görmek için dosyaya bilerek yanlış bir önsav ekledim; derleme yalnızca orada durdu (çalıştırma 51177003439, `results/raw/phase3-K2a-false-lemma-run51177003439.log`), sonra geri aldım.

**Deneme sayısı:** 3 kanıtlı derleme (yanlış önsav denemesi hariç). İlki eksik bir içe aktarma yüzünden derlenmedi, ikincisinde `decode` tanımı ve 7 örnek geçti, üçüncüsünde kanıtın tamamı ilk yazıldığı hâliyle geçti.

**Kanıt satırları:** `proofs/Decode.antt` içinde 26 önsav, yorumlar ve içe aktarmalar dışında yaklaşık 290 satır, hepsi elle yazılmış eşitlik zincirleri; yalnızca birkaç yaprak olgu (`digit-back`, `cell-shows` gibi) `grind_qf` ve `omega` ile kapandı. Ana adımlar: bir hücrenin geri okunması, bir satırın hücrelerinin geri okunması (`cells-read`, satır üzerinde tümevarım), satırın uzunluğuyla atlanması, bütün satırların geri okunması (`lines-read`, satır sayısı üzerinde tümevarım) ve kenarlıklarla birlikte bütün çıktı (`k2a`).

**Süre:** K2a başlangıç okuması 00:08, kanıtın geçtiği çalıştırmanın bitişi 00:39, bitiş okuması 00:45 (İstanbul), yaklaşık 37 dakika. Kullanım 94 $'dan 99 $'a çıktı, yaklaşık 5 $.

**Yardım:** Proje sahibinden yardım alınmadı. Kanıtı yazmadan önce Rattle'ın sabitlenmiş commit'teki kütüphanesinden (`native.List`, `native.Bool`, `std.Bool`) önsav adlarını ve işleçlerin bağlanma yönünü (`++` ve `&&` sola bağlanıyor) okudum.

**Takıldığım yer:** Takılmadım. Uzun eşitlik zincirlerini elle yazmak yerine küçük bir Python betiğiyle ürettim, böylece aynı terimlerin tekrarında yazım hatası olmadı. K1'de öğrenilen biçim (yakıt, adım önsavları) burada doğrudan işe yaradı.

## K2b: Bayt kaybolmaz (kısaltma açık, konum sütunu görünür)

**Sonuç:** Kanıtlandı, 2026-12-23. Çalıştırma 51185538897'de bütün kanıtlar denetlenerek geçti, aksiyom yok. Ham günlük `results/raw/phase4-K2b-run51185538897.log`. Aynı commit'te kanıtsız derleme hexyl'le karşılaştırıldı ve fark çıkmadı (çalıştırma 51185538762).

**Ne kanıtlandı:** `proofs/Squeezed.antt` içindeki `k2b` teoremi:

> `decode_squeezed color border characters panels position (render color border true characters panels true position input) ≡ input`

İlk `true` konum sütununun görünmesi, ikincisi kısaltmanın açık olması. Koşullar: `1 ≤ panels`, `all_bytes input ≡ true`, `position < 2^64` ve `length input < 2^64` (bir dosya bundan uzun olamaz). Görev tanımındaki ön koşul "konum sütunu görünür veya kısaltma kapalı" idi; kısaltma kapalı hâli K2a, görünür sütunla kısaltmalı hâli K2b kapsıyor. Konum sütunu gizli ve kısaltma açıkken kaç satırın atlandığı çıktıdan okunamaz; bu durum teoremin dışında.

**`decode_squeezed` nasıl okuyor:** K2a'daki okuyucuya üç şey ekleniyor. Her satırın konum sütunundaki onaltılık basamaklar çiftler hâlinde baytlara çevrilip büyük uçlu (big-endian) sayı olarak okunuyor. Konum sütununda `*` olan bir satır, kendinden önceki satırın tek bir bayt değeriyle dolu satırların başladığını gösteriyor; ondan sonraki satırın konumu, bu satırların kaç bayt tuttuğunu söylüyor (konumlar 2^64'te başa döndüğü için fark 2^64'e göre alınıyor). Bir `*` dizisi dosyanın sonuna kadar sürerse hexyl'in yazdığı baytsız son satırın konumu aynı işi görüyor.

**Tanımın sınanması:** `proofs/Examples.antt` içinde 7 örnek: sıfırlarla dolu girdi, tekrar sonrası farklı veri, satır ortasında biten tekrar, iki ayrı tekrar dizisi, 2^64'ü geçip başa dönen konum, tekrarsız girdi ve boş girdi. Kanıt dosyasına bilerek yanlış bir önsav ekleyince derleme yalnızca orada durdu (çalıştırma 51186337939, `results/raw/phase4-K2b-false-lemma-run51186337939.log`), sonra geri aldım.

**Deneme sayısı:** 5 kanıtlı derleme (yanlış önsav denemesi hariç). İlki `decode_squeezed` tanımı ve örneklerdi; yeni branch'te önbellek olmadığı için 13 dakika sürdü ve geçti. İkincisinde 10 hata çıktı: bir tanım satırının imzadaki adları kullanamaması, `append_assoc` argümanlarında eksik parantez, dışa açık önsavların imzasında özel adlar ve türü belirsiz bir boş liste. Üçüncüsünde mod fonksiyonlarının açılmadığı iki hata kaldı (`abbrev` gerekiyordu). Dördüncüsü geçti.

**Kanıt satırları:** `proofs/Squeezed.antt` yaklaşık 700 satır (çoğu uzun terimler; Python betiğiyle üretildi), 30'a yakın önsav. Ana adımlar: konumun sütundan geri okunması (`digits-back`, `column-back`; baştaki sıfır baytların değeri değiştirmediği `lead-zeros`), `*` satırının ayırt edilmesi (`star-seen`, `data-unseen`), bir veri satırı adımı (`data-step`), baytsız son satır (`zero-step`) ve kısaltma durum makinesinin üç durumu üzerinde satır satır tümevarım (`sq-lines`, 13 durum).

**Süre:** Başlangıç okuması 00:45 (Aşama 3'ün bitiş okuması), kanıtın geçtiği çalıştırmanın bitişi 01:25, bitiş okuması 01:31 (İstanbul), yaklaşık 46 dakika. Kullanım 99 $'dan 107 $'a çıktı, yaklaşık 8 $.

**Yardım:** Proje sahibinden yardım alınmadı.

**Takıldığım yer:** Hataların hepsi dilin kurallarıyla ilgiliydi (adların görünürlüğü, açılma), mantıkla ilgili değil. Her biri hata iletisinin önerdiği değişiklikle bir denemede çözüldü.

## Aşama 5: deneylerde kanıtın davranışı ve bakım maliyeti

Ayrıntılı tablolar `REPORT.md` dosyasında; burada kanıt yazımıyla ilgili kısım var.

**Hata ekleme (9.1):** 13 hatalı Rattle sürümünün 12'sinde kanıtlı derleme durdu ve her seferinde hatalı fonksiyonun sözleşme maddesini gösterdi (`push_end`, `cell_at`, `hex_digit`, `push_full_line`, `push_char`, `color_of`, `run`, `Source::fill`). Durmayan tek sürüm, kanıtlanmamış G/Ç katmanındaki H10w. Ham günlükler `results/raw/phase5/experiments-run51194811648/`.

**Zararsız değişiklikler (9.2):**

- Z1 (yerel değişkenin adı): Döngü değişmezi değişkeni adıyla andığı için kırıldı (`now.rest`). Onarım 1 deneme: değişmezde iki yerde adı değiştirmek. Yeşil (Z1-fix1).
- Z2 (iki bağımsız satırın yeri): Kırılmadı.
- Z3 (döngü gövdesini ayrı fonksiyona taşımak): Yeni fonksiyonun sözleşmesi olmadığı için kırıldı. Onarım 1 deneme: `push_hex_step`'e `index < width` ön koşulu ve gövdenin `hex_cell` ile `cell_state` karşılığını söyleyen iki `ensures` (11 satır). Yeşil (Z3-fix1).

İki onarımın maliyeti Aşama 5'in genel kredisi içinde ayrı okunamayacak kadar küçük kaldı. Her biri kırılan hedefin iletisini okuyarak, ilk denemede yazıldı.

**Sözleşme bozma (9.3):** S1 ve S3 kanıtı hiç etkilemedi. S2'de çağıranların ön koşul hedefleri kaldı. S4'te K2a ve K2b'nin kanıt metni `byte_at` ve `line_bytes`'ın yeni tanımına uymadığı için kırıldı (`Decode.antt` 122 ve 142, `Squeezed.antt` 269); kanıt metni uyarlanmadı, çünkü değişiklik iki teoremin de temel okuma önsavına dokunuyor ve uyarlama K2b kadar büyük bir iş görünüyor. Görev tanımı en çok üç deneme izin veriyor; sıfır deneme yapıldı ve sonuç "sonuçsuz" olarak kaydedildi. S5'te teorem genelleştirilince tür uyuşmadı; aynı dosyaya eklenen `s5-witness` önsavı (konum gizliyken 16 ve 24 sıfır baytının aynı çıktıyı vermesi) hesaplamayla (`refl`) yazıldı ve derleme onda hata göstermedi; Rattle aynı dosyadaki öteki hatalardan sonra da denetime devam ediyor (S4'te `Decode.antt`'ta iki ayrı hata raporlandı). Aynı durumda hexyl de iki girdiye bayt bayt aynı çıktıyı veriyor. Yani genelleştirilmiş teorem gerçekten yanlış.
