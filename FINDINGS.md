# Bulgular

Bu dosya hexyl v0.17.0'da ve Rattle'da karşılaşılan hataları ve tuhaflıkları kaydeder. hexyl'deki hatalar düzeltilmez; Rattle sürümü (D) onları da aynen yapar, çünkü doğruluğun ölçütü hexyl ile bayt bayt aynı çıktıdır.

## B-001: 8 haneyi aşan konumda sütun kayması (hexyl, görsel)

**Bulunduğu yer:** Aşama 1, `SPEC.md` örnekleri toplanırken, 2026-12-22.

Konum 0xFFFFFFFF'i aştığında hexyl konumu 10 (ya da daha fazla) haneyle yazar, ama başlık ve taban çizgisi her zaman 8 karakterlik bir konum sütunu çizer. Bu yüzden o satırların ayırıcıları başlığın ayırıcılarıyla hizalanmaz. Örnek, 4.294.967.300 baytlık seyrek bir dosyada `--panels 1 --color never -s 4294967296` ile alındı:

```
┌────────┬─────────────────────────┬────────┐
│0100000000│ 00 00 00 00             │⋄⋄⋄⋄    │
└────────┴─────────────────────────┴────────┘
```

Bu bir veri hatası değil, yalnızca hizalama sorunudur; gösterilen baytlar ve konum doğrudur. D aynı çıktıyı üretecek. Sabit takım ve rastgele karşılaştırma 4 GiB'lık girdiler kullanmadığı için bu durum orada ölçülmüyor.

## R-001: Kanıtsız Rattle derlemesi tampon sınırını çalışma anında denetlemiyor (Rattle, gözlem)

**Bulunduğu yer:** Aşama 5, 9.1'deki H11 deneyi, 2026-12-23 (çalıştırma 51194811648, `results/raw/phase5/experiments-run51194811648/H11.log`).

`Source::fill` döngüsü bir bayt fazla dönecek biçimde değiştirildiğinde (`filled <= line.len()`), kanıtlı derleme K0'ın dizi sınırı hedefinde durdu. Aynı kodun kanıtsız derlemesi (`rattle build --unproved`) ise `0123456789abcdef0123` girdisinde hata vermeden 0 koduyla çıktı ve ikinci satırın ilk baytını sessizce kaybetti. hexyl'e eklenen karşılığı Rust'ın sınır denetimiyle çöktü (çıkış kodu 101). Rattle'da bellek güvenliği çalışma anı denetiminden değil kanıttan geliyor; kanıtsız derleme bu korumayı taşımıyor. Bu bir hata bildirimi değil, kanıtsız derlemenin yalnızca geliştirme sırasında kullanılması gerektiğini gösteren bir gözlem.

## R-002: `Source` değişmezi tampon boyutunu sabitin adıyla değil sayıyla anıyor (bu projenin kodu)

**Bulunduğu yer:** Aşama 5, Ö7 ölçümü, 2026-12-23 (çalıştırma 51190412098, `results/raw/phase5/measurements-proofs-run51190412098.log`).

`rattle/src/main.rt` içindeki `Source` türünün değişmezi `end ≤ 8192` diyor, `end ≤ CHUNK` demiyor. Bu yüzden `CHUNK` sabitini küçültmek çıktıyı değiştirmediği hâlde K0'ı kırıyor: `start < end ≤ 8192` bilgisi `start < CHUNK`'ı vermiyor. Kod Aşama 5'ten önce dondurulduğu için düzeltilmedi; Ö6 ve Ö7'de sabit değişikliği olarak `LARGEST_COUNT` kullanıldı. Değişmez ileride `CHUNK` ile yazılırsa sorun ortadan kalkar.

## T-001: hexyl'in testleri karakter sütununa ham ESC yazılmasını yakalamıyor (hexyl'in testleri)

**Bulunduğu yer:** Aşama 5, 9.1'deki H8 deneyi, 2026-12-23.

hexyl'in karakter tablosu `0x1B`'yi ham yazacak biçimde değiştirildiğinde 10 `--lib`, 5 `--bins` ve 41 entegrasyon testinin hepsi geçti. Böyle bir değişiklik, gösterilen dosyanın terminale komut göndermesine izin verir. Bu hexyl'in kodunda bir hata değil, testlerinde bir boşluk; görev tanımı gereği hexyl'e bildirilmedi.
