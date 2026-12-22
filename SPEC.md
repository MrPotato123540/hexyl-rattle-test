# Rattle sürümünün tanımı (SPEC)

**Sürüm:** Aşama 1, 2026-12-22. Başvuru programı hexyl v0.17.0 (etiket `v0.17.0`, commit `8eb6d4771ce1ec7af65d06bd335457783b77d557`).

Bu belge, Rattle ile sıfırdan yazılacak sürümün (D) neyi yapacağını ve neyi yapmayacağını tanımlar. Doğruluğun ölçütü tektir: aynı girdi ve aynı seçeneklerle D'nin standart çıktısı ve çıkış kodu, hexyl v0.17.0'ınkiyle (A) bayt bayt aynı olmalıdır. Bu belgedeki bütün örnek çıktılar A'nın kendisinden alındı; belge ile A çelişirse A haklıdır ve belge düzeltilir. hexyl'de bir hata bulunursa D onu da aynen yapar, hata ise `FINDINGS.md` dosyasına yazılır.

A bu makinede `cargo build --release --locked` ile derlendi (rustc 1.97.0). Çıkan dosyanın SHA-256 değeri `7c4e6b58a5c1985bbe061ad58f516b35733440bf29da09c977680779a784004c`.

## 1. Desteklenen seçenekler

D, hexyl'in seçeneklerinden yalnızca aşağıdakileri tanır. Her seçeneğin hexyl'deki bütün yazılışları desteklenir: `--skip 5`, `--skip=5`, `-s 5` ve `-s5` aynı anlama gelir. Seçeneklerin sırası önemli değildir.

| Seçenek | Anlamı | Değerler |
|---|---|---|
| `FILE` | Okunacak dosya. Verilmezse ya da `-` verilirse standart girdi okunur. | yol |
| `--panels N` | Satırdaki 8 baytlık hex paneli sayısı. Satır başına 8×N bayt gösterilir. | 1 ve üstü tamsayı |
| `--color WHEN` | Renkli çıktı. | `always`, `never` |
| `--border STYLE` | Kenarlık biçimi. | `unicode`, `ascii`, `none` |
| `-P`, `--no-position` | Konum sütununu gizler. | |
| `--no-characters` | Karakter panelini gizler. | |
| `-p`, `--plain` | Sade çıktı (aşağıda 5. bölüm). | |
| `-v`, `--no-squeezing` | Tekrarlanan satırları sıkıştırmaz. | |
| `-s N`, `--skip N` | Girdinin ilk N baytını atlar. | onluk tamsayı |
| `-n N`, `--length N` | En fazla N bayt gösterir. | onluk tamsayı |

Test düzeni her çalıştırmada `--panels` ve `--color` değerlerini açıkça verir. Bu yüzden D'nin terminal genişliğine ya da terminalin renk desteğine bakması gerekmez; varsayılanlar 10. bölümde belgelendi ama ölçülmüyor.

## 2. Desteklenmeyenler

Şunlar D'nin kapsamı dışındadır ve test edilmez: `--color auto`, `--color force`; `--panels auto`; `--character-table` seçeneğinin `default` dışındaki değerleri (ASCII, CP437, CP1047 ve codepage tabloları); `-o`/`--display-offset`; `--block-size`; `-g`/`--group-size`; `--endianness`, `-e`; `-b`/`--base`; `--terminal-width`; `-i`/`--include`; `--completion`; `--color-scheme`; `--help` ve `--version`. `--skip` ve `--length` için birimli (`5kiB`), onaltılık (`0x10`), negatif (`-5`, `--skip=-5`) ve blok sayılı yazılışlar da kapsam dışıdır.

Geçersiz argümanlar da kapsam dışıdır. A bunlarda clap kütüphanesinin uzun hata metinlerini yazar ve 1 ya da 2 koduyla çıkar; D'nin bu metinleri taklit etmesi beklenmez. Örneğin `--panels 0` için A `failed to parse --panels arg "0" as unsigned nonzero integer` yazıp 1 ile, `-s -5` için `unexpected argument '-5' found` yazıp 2 ile çıkar. Okunamayan dosya ve `HEXYL_COLOR_*` ortam değişkenleri de kapsam dışıdır.

## 3. Satırın yapısı

Her çıktı satırı, solda isteğe bağlı bir konum sütunu, ortada N tane hex paneli ve sağda isteğe bağlı N tane karakter paneli taşır. Kenarlık açıkken bunların üstünde bir başlık, altında bir taban çizgisi bulunur.

```
$ hexyl --panels 2 --color never len017.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 64 00 01 48 77 30 0a 80 ┊ 6c 6c 33 0c fe 20 20 09 │d⋄•Hw0_×┊ll3_×  _│
│00000010│ 7f                      ┊                         │•       ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

**Konum sütunu.** Satırın ilk baytının girdideki sırası, küçük harfli onaltılık olarak yazılır. Değer büyük-endian baytlara ayrılır ve baştaki sıfır baytlar atlanır, ama en az 4 bayt kalır; bu yüzden konum en az 8 hane, gerekirse 10, 12 ve daha fazla hane olur. Başlık ve taban her zaman 8 karakterlik bir sütun çizer; konum 8 haneyi aşınca yalnızca o satır kayar (`FINDINGS.md`, B-001):

```
$ hexyl --panels 1 --color never -s 4294967296 sparse.bin   # 4.294.967.300 baytlık seyrek dosya
┌────────┬─────────────────────────┬────────┐
│0100000000│ 00 00 00 00             │⋄⋄⋄⋄    │
└────────┴─────────────────────────┴────────┘
```

**Hex paneli.** Her panel 25 karakter genişliğindedir: bir boşluk, ardından 8 hücre. Her hücre iki küçük harfli onaltılık hanedir ve hücreler arasında birer boşluk vardır; son hücreden sonra da bir boşluk gelir. Girdi bittiği için boş kalan hücreler iki boşlukla doldurulur.

**Karakter paneli.** Her panel 8 karakterdir; her bayt bir karakterle gösterilir, boş kalan yerler boşluktur.

**Ayırıcılar.** Satır dış ayırıcıyla başlar ve biter; konum sütunu ile ilk hex paneli arasında ve son hex paneli ile ilk karakter paneli arasında da dış ayırıcı vardır. Aynı türden paneller arasında iç ayırıcı kullanılır.

**Başlık ve taban.** Konum sütunu görünüyorsa `sol köşe + 8 yatay çizgi + sütun ayırıcı`, görünmüyorsa yalnızca `sol köşe` yazılır. Sonra (N−1) kez `25 yatay çizgi + sütun ayırıcı` ve bir kez `25 yatay çizgi` gelir. Karakter paneli görünüyorsa `sütun ayırıcı`, (N−1) kez `8 yatay çizgi + sütun ayırıcı` ve bir kez `8 yatay çizgi` eklenir. Satır `sağ köşe` ile biter.

Çıktı, girdinin hangi parçalar halinde okunduğuna bağlı değildir.

## 4. Kenarlıklar

| Öğe | `unicode` | `ascii` | `none` |
|---|---|---|---|
| Başlık köşeleri ve ayırıcı | `┌` `┬` `┐` | `+` `+` `+` | başlık yazılmaz |
| Taban köşeleri ve ayırıcı | `└` `┴` `┘` | `+` `+` `+` | taban yazılmaz |
| Yatay çizgi | `─` | `-` | |
| Dış ayırıcı | `│` | `\|` | boşluk |
| İç ayırıcı | `┊` | `\|` | boşluk |

```
$ hexyl --panels 2 --color never --border ascii len009.bin
+--------+-------------------------+-------------------------+--------+--------+
|00000000| 64 00 01 48 77 30 0a 80 | 6c                      |d⋄•Hw0_×|l       |
+--------+-------------------------+-------------------------+--------+--------+

$ hexyl --panels 2 --color never --border none len009.bin
 00000000  64 00 01 48 77 30 0a 80   6c                       d⋄•Hw0_× l        
```

`none` ile satırların sonundaki boşluklar da çıktının parçasıdır.

## 5. Panelleri gizleme ve sade çıktı

`-P` konum sütununu, `--no-characters` karakter panellerini kaldırır. Kaldırılan sütunun ayırıcısı da gider, ama satırın başındaki dış ayırıcı her zaman yazılır.

```
$ hexyl --panels 2 --color never --no-characters len009.bin
┌────────┬─────────────────────────┬─────────────────────────┐
│00000000│ 64 00 01 48 77 30 0a 80 ┊ 6c                      │
└────────┴─────────────────────────┴─────────────────────────┘

$ hexyl --panels 3 --color never -P len017.bin
┌─────────────────────────┬─────────────────────────┬─────────────────────────┬────────┬────────┬────────┐
│ 64 00 01 48 77 30 0a 80 ┊ 6c 6c 33 0c fe 20 20 09 ┊ 7f                      │d⋄•Hw0_×┊ll3_×  _┊•       │
└─────────────────────────┴─────────────────────────┴─────────────────────────┴────────┴────────┴────────┘
```

`-p` hem konum sütununu hem karakter panellerini gizler. Ayrıca `--color` ve `--border` verilmemişse onların varsayılanını `never` ve `none` yapar. `--color` ya da `--border` açıkça verilmişse açık değer geçerlidir; test düzeni `--color` değerini hep verdiği için `-p` ile renkli çıktı da test edilir.

```
$ hexyl --panels 2 --color never -p len017.bin
  64 00 01 48 77 30 0a 80   6c 6c 33 0c fe 20 20 09  
  7f                                                 
```

## 6. Bayt türleri, karakterler ve renkler

Her bayt beş türden birine girer. Karakter paneli hexyl'in varsayılan karakter tablosunu kullanır.

| Tür | Hangi baytlar | Karakter | Renk kodu |
|---|---|---|---|
| NULL | `00` | `⋄` | `\x1b[90m` (parlak siyah) |
| Yazdırılabilir ASCII | `21`–`7e` | baytın kendisi | `\x1b[36m` (camgöbeği) |
| ASCII boşluk karakterleri | `20`, `09`, `0a`, `0c`, `0d` | `20` için boşluk, ötekiler için `_` | `\x1b[32m` (yeşil) |
| Öteki ASCII | `01`–`08`, `0b`, `0e`–`1f`, `7f` | `•` | `\x1b[32m` (yeşil) |
| ASCII dışı | `80`–`ff` | `×` | `\x1b[33m` (sarı) |

Konum sütunu ve sıkıştırma satırındaki `*` işareti de `\x1b[90m` rengiyle yazılır. Renk sıfırlama kodu `\x1b[39m` dir. `0b` (dikey sekme) Rust'ın `is_ascii_whitespace` tanımına girmediği için "öteki ASCII" sayılır.

## 7. Renk kodlarının yazılış kuralı

Renk açıkken renk kodları şu kurallarla yazılır; renk kapalıyken hiç kaçış dizisi yazılmaz.

1. Konum sütunu açıksa, dış ayırıcıdan sonra `\x1b[90m`, konum haneleri ve `\x1b[39m` yazılır.
2. `-P` verilmişse bile dış ayırıcıdan sonra `\x1b[90m` yazılır; ardından hane ve sıfırlama kodu gelmez.
3. Her hex paneli ve her karakter paneli, rengi "henüz yazılmamış" durumdan başlatır. Panel içinde bir baytın rengi, bir önceki baytın renginden farklıysa (ya da panelin ilk baytıysa) renk kodu baytın önüne yazılır; aynıysa yazılmaz. Burada "renk" kodun kendisidir: ASCII boşluk karakterleri ile öteki ASCII baytları aynı `\x1b[32m` kodunu taşıdığı için, bunlar arasında geçerken yeni kod yazılmaz.
4. Her panelin sonunda, o panelde hiç renk yazılmamış olsa bile `\x1b[39m` yazılır. Hex panelinde bu kod, boş hücrelerin dolgusundan sonra ve paneli kapatan boşluktan önce gelir; karakter panelinde dolgudan sonra gelir.

A'nın gerçek baytları (`--panels 1 --color always`, başlık ve taban çıkarıldı):

```
len009.bin:
'│\x1b[90m00000000\x1b[39m│ \x1b[36m64 \x1b[90m00 \x1b[32m01 \x1b[36m48 77 30 \x1b[32m0a \x1b[33m80\x1b[39m │\x1b[36md\x1b[90m⋄\x1b[32m•\x1b[36mHw0\x1b[32m_\x1b[33m×\x1b[39m│'
'│\x1b[90m00000008\x1b[39m│ \x1b[36m6c                     \x1b[39m │\x1b[36ml       \x1b[39m│'

-P ile squeeze_ends_at_eof.bin (ilk satır):
'│\x1b[90m \x1b[90m00 00 00 00 00 00 00 00\x1b[39m │\x1b[90m⋄⋄⋄⋄⋄⋄⋄⋄\x1b[39m│'
```

İkinci örnekte `\x1b[90m` iki kez görünür: biri 2. kuraldan, öteki hex panelinin 3. kurala göre yeniden yazdığı renkten gelir.

`-p --color always` ile satır yine dış ayırıcının yerini tutan boşlukla başlar ve konum rengi yazılır:

```
' \x1b[90m \x1b[36m64 \x1b[90m00 \x1b[32m01 \x1b[36m48 77 30 \x1b[32m0a \x1b[33m80\x1b[39m   \x1b[36m6c                     \x1b[39m  '
```

## 8. Tekrarlanan satırların sıkıştırılması

`-v` verilmemişse hexyl tekrarlanan satırları sıkıştırır. Kurallar:

1. Sıkıştırma yalnızca bütün baytları aynı değerde olan tam bir satıra uygulanır. Aynı içeriği tekrarlayan ama birden fazla bayt değeri taşıyan satırlar (örneğin `ABAB...`) sıkıştırılmaz.
2. Böyle bir satırın ilki normal yazılır. Hemen ardından aynı satır gelirse onun yerine bir `*` satırı yazılır. Daha sonra gelen aynı satırlar hiç yazılmaz.
3. `*` satırında konum sütununun yerine `*` ve 7 boşluk, panellerin yerine boş hücreler yazılır.
4. Yarım kalan son satır hiçbir zaman sıkıştırılmaz.
5. Girdi, satırlar atlanırken biterse hexyl bir satır daha yazar: konum sütununda o anki sıra, panellerde boş hücreler bulunur.
6. `-P` ile `*` işareti ilk hex panelinin ilk hücresine geçer: hücre, boşluk ve iki hane yerine `*` ve iki boşluk olur. 5. kuraldaki son satırda da bu hücre `*` gösterir.

```
$ hexyl --panels 2 --color never squeeze_ends_midline_other.bin   # 48 sıfır bayt + "ABCDE"
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*       │                         ┊                         │        ┊        │
│00000030│ 41 42 43 44 45          ┊                         │ABCDE   ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never squeeze_ends_at_eof.bin   # 64 sıfır bayt
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*       │                         ┊                         │        ┊        │
│00000040│                         ┊                         │        ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never -P squeeze_ends_at_eof.bin
┌─────────────────────────┬─────────────────────────┬────────┬────────┐
│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*                        ┊                         │        ┊        │
│*                        ┊                         │        ┊        │
└─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never squeeze_ends_midline_same.bin   # 53 sıfır bayt
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000000│ 00 00 00 00 00 00 00 00 ┊ 00 00 00 00 00 00 00 00 │⋄⋄⋄⋄⋄⋄⋄⋄┊⋄⋄⋄⋄⋄⋄⋄⋄│
│*       │                         ┊                         │        ┊        │
│00000030│ 00 00 00 00 00          ┊                         │⋄⋄⋄⋄⋄   ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

Renk açıkken `*` satırının baytları şöyledir (`--panels 1`):

```
'│\x1b[90m*\x1b[39m       │                        \x1b[39m │        \x1b[39m│'      (konum sütunu açık)
'│\x1b[90m\x1b[90m*\x1b[39m                       \x1b[39m │        \x1b[39m│'      (-P ile)
```

## 9. Boş girdi: "No content"

Gösterilecek hiç bayt yoksa (boş dosya, `--length 0`, girdinin sonunu aşan `--skip`) hexyl başlığı ve tabanı normal yazar, arada tek bir "No content" satırı yazar. Bu satır hexyl'in bilinen bir tuhaflığını taşır: kenarlık biçimi ne olursa olsun `│` karakteri sabit yazılmıştır ve genişlikler panel sayısına göre değişmez.

Satır şöyle kurulur: konum sütunu açıksa `│` ve 8 boşluk; sonra `│`, ` No content` yazısı 24 karaktere tamamlanarak, `│`, 25 boşluk ve `│`; karakter paneli açıksa ayrıca 8 boşluk, `│`, 8 boşluk ve `│`. Renk açık olsa bile bu satırda kaçış dizisi yoktur.

```
$ hexyl --panels 2 --color never empty.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│        │ No content              │                         │        │        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘

$ hexyl --panels 2 --color never --border ascii empty.bin
+--------+-------------------------+-------------------------+--------+--------+
│        │ No content              │                         │        │        │
+--------+-------------------------+-------------------------+--------+--------+

$ hexyl --panels 5 --color never --border ascii -P --no-characters empty.bin
+-------------------------+-------------------------+-------------------------+-------------------------+-------------------------+
│ No content              │                         │
+-------------------------+-------------------------+-------------------------+-------------------------+-------------------------+

$ hexyl --panels 2 --color never -p empty.bin
│ No content              │                         │
```

## 10. `--skip`, `--length` ve varsayılanlar

`--length N` girdiyi en fazla N baytla sınırlar. `--skip N` girdinin ilk N baytını atlar ve konum sütunu atlanan bayt sayısından başlar:

```
$ hexyl --panels 2 --color never -s 3 -n 5 len033.bin
┌────────┬─────────────────────────┬─────────────────────────┬────────┬────────┐
│00000003│ 48 77 30 0a 80          ┊                         │Hw0_×   ┊        │
└────────┴─────────────────────────┴─────────────────────────┴────────┴────────┘
```

Dosyada hexyl `--skip` için dosyayı ileri sarar, standart girdide ise baytları okuyup atar. Bu fark yalnızca atlanan değer girdiden uzunsa ortaya çıkabilir, ama o durumda gösterilecek bayt kalmadığı için iki yol da "No content" satırını yazar ve çıktılar aynıdır. `-s 30 len033.bin` hem dosyadan hem standart girdiden `0000001e` konumundan başlayan aynı çıktıyı, `-s 40` ise her ikisinde de "No content" verir.

Varsayılanlar (test düzeni kullanmasa da kayıt için): renk `NO_COLOR` tanımlı değilse `always`, kenarlık `unicode`, panel sayısı terminal genişliğine göre en fazla 2; standart çıktı terminal değilse 2.

## 11. Test düzeni

Karşılaştırma `bench/compare.py` ile yapılır ve D'nin aşağıdaki iki koşulu geçmesi gerekir.

- **Sabit takım (`suite`):** `bench/gen_inputs.py` ile üretilen 26 girdi (`tests/inputs/`), 23 seçenek kümesiyle, hem dosyadan hem standart girdiden çalıştırılır: 1.196 durum.
- **Rastgele karşılaştırma (`fuzz`):** sabit tohumla üretilen rastgele girdi ve seçenek çiftleri. Seçenekler her zaman `--panels` (1, 2, 3, 4, 5, 8) ve `--color` (`always`, `never`) içerir; kenarlık, `-P`, `--no-characters`, `-p`, `-v`, `--skip` ve `--length` rastgele eklenir, yazılışları ve sıraları karıştırılır, girdi dosyadan ya da standart girdiden verilir.

Her çalıştırmada ortamdan `NO_COLOR` ve `HEXYL_COLOR_*` silinir, `LC_ALL=C` konur. Standart çıktı ve çıkış kodu karşılaştırılır.

Aşama 1'de test düzeni A'nın kendisine karşı denendi. Ham sonuçlar `results/raw/` altında:

| Deneme | Durum | Fark | Dosya |
|---|---|---|---|
| A ile A, sabit takım | 1.196 | 0 | `phase1_suite_A_vs_A.json` |
| A ile A, rastgele (tohum 20261222) | 100.000 | 0 | `phase1_fuzz_A_vs_A.json` |
| A ile bilerek bozulmuş A (`┊` yerine `\|`) | 2.000 | 776 | `phase1_fuzz_A_vs_altered_A.json` |

Üçüncü satır, test düzeninin gerçek bir farkı yakaladığını göstermek için yapıldı. 100.000 rastgele durumun hangi özelliklere ulaştığı `phase1_fuzz_coverage.json` dosyasında: örneğin 15.294 durumda `*` satırı, 17.443 durumda "No content" satırı, 41.391 durumda renk kodu çıktı.
