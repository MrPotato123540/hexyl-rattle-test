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
