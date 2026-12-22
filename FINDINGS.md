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
