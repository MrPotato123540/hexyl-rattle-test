# Bulgular

Bu dosya hexyl v0.17.0'da, Rattle'da ve bu deponun kodunda karşılaşılan hataları ve tuhaflıkları kaydeder. hexyl'deki hatalar düzeltilmez; Rattle sürümü onları da aynen yapar, çünkü doğruluğun ölçütü hexyl ile bayt bayt aynı çıktıdır. Hiçbiri hexyl'e ya da Rattle'a bildirilmedi.

## B-001: 8 haneyi aşan konumda sütun kayması (hexyl, görsel)

Konum 0xFFFFFFFF'i aştığında hexyl konumu 10 (ya da daha fazla) haneyle yazar, ama başlık ve taban çizgisi her zaman 8 karakterlik bir konum sütunu çizer. Bu yüzden o satırların ayırıcıları başlığın ayırıcılarıyla hizalanmaz. Örnek, 4.294.967.300 baytlık seyrek bir dosyada `--panels 1 --color never -s 4294967296` ile alındı:

```
┌────────┬─────────────────────────┬────────┐
│0100000000│ 00 00 00 00             │⋄⋄⋄⋄    │
└────────┴─────────────────────────┴────────┘
```

Bu bir veri hatası değil, yalnızca hizalama sorunudur; gösterilen baytlar ve konum doğrudur. Rattle sürümünün tanımı da 2^32 konumunu 10 haneyle yazıyor (`rattle/proofs/Examples.antt` içindeki `example-position_wide`). Sabit takım ve rastgele karşılaştırma 4 GiB'lık girdiler kullanmadığı için bu durum orada ölçülmüyor.

## R-001: Kanıtsız Rattle derlemesi tampon sınırını çalışma anında denetlemiyor (Rattle, gözlem)

**Kaynak:** [experiments.md](experiments.md), H11; günlük `results/experiments/H11.log` (çalıştırma 51313579913).

`Source::fill` döngüsü bir bayt fazla dönecek biçimde değiştirildiğinde (`filled <= line.len()`), kanıtlı derleme K0'ın dizi sınırı hedefinde durdu. Aynı kodun kanıtsız derlemesi (`rattle build --unproved`) ise `0123456789abcdef0123` girdisinde hata vermeden 0 koduyla çıktı ve ikinci satırın ilk baytını sessizce kaybetti (100.000 rastgele durumun 57.786'sında fark). hexyl'e eklenen karşılığı Rust'ın sınır denetimiyle çöktü (çıkış kodu 101; 82.557 durumda fark). Rattle'da bellek güvenliği çalışma anı denetiminden değil kanıttan geliyor; kanıtsız derleme bu korumayı taşımıyor. Bu bir hata bildirimi değil, kanıtsız derlemenin yalnızca geliştirme sırasında kullanılması gerektiğini gösteren bir gözlem.

## R-002: `Source` değişmezi tampon boyutunu sabitin adıyla değil sayıyla anıyor (bu projenin kodu)

**Kaynak:** `rattle/src/main.rt`, satır 25 ve 363.

`rattle/src/main.rt` içindeki `Source` türünün değişmezi `end ≤ 8192` diyor, `end ≤ CHUNK` demiyor. Bu yüzden `CHUNK` sabitini küçültmek çıktıyı değiştirmediği hâlde K0'ı kırıyor: `start < end ≤ 8192` bilgisi `start < CHUNK`'ı vermiyor. Bu, ölçümler hazırlanırken `CHUNK`'ı değiştiren ilk denemede görüldü; o denemenin günlüğü saklanmadı. Kod deneylerden önce dondurulduğu için düzeltilmedi; ölçümlerde tek satırlık sabit değişikliği olarak `LARGEST_COUNT` kullanılıyor (`bench/edit.py`). Değişmez `CHUNK` ile yazılırsa sorun ortadan kalkar.

## T-001: hexyl'in testleri karakter sütununa ham ESC yazılmasını yakalamıyor (hexyl'in testleri)

**Kaynak:** [experiments.md](experiments.md), H8; günlük `results/experiments/H8.log` (çalıştırma 51313579913).

hexyl'in karakter tablosu `0x1B`'yi ham yazacak biçimde değiştirildiğinde 10 `--lib`, 5 `--bins` ve 41 entegrasyon testinin hepsi geçti. Böyle bir değişiklik, gösterilen dosyanın terminale komut göndermesine izin verir. Bu hexyl'in kodunda bir hata değil, testlerinde bir boşluk.
