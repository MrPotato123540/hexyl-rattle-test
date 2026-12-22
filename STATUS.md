# Durum

**Son güncelleme:** 2026-12-22 (Aşama 1 sonu)

Aşama 0 tamamlandı; belgeleri `docs/phase0/` altında.

Rattle derleyicisi, `anthropics/rattle` commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`'dan GitHub Actions üzerinde kaynaktan derlendi. Çalıştırma 51065885581 (ikinci deneme) tek işte, 298 dakikada bitti; 4. ve 5. aşamalar bayt bayt aynı çıktı. Çıkan `rattle` dosyasının SHA-256 değeri `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` ve topluluğun yayımladığı değerle aynı. Derleme günlüğü `results/raw/build-rattle-run51065885581-attempt2.log` dosyasında; derleyici paketi o çalıştırmanın `rattle-compiler` çıktısında 90 gün saklanıyor.

Aşama 1 tamamlandı. hexyl v0.17.0 (A) bu makinede derlendi. Rattle sürümünün neyi yapacağı `SPEC.md` dosyasında, A'nın gerçek çıktılarından örneklerle tanımlandı. Karşılaştırma düzeni (`bench/compare.py`) ve 26 test girdisi (`tests/inputs/`) hazır. Düzen A'nın kendisine karşı denendi: 1.196 sabit durumda ve 100.000 rastgele durumda hiç fark çıkmadı, bilerek bozulmuş bir A'ya karşı ise 2.000 durumun 776'sında fark yakaladı. B sürümü proje sahibinin kararıyla çıkarıldı (`DECISIONS.md`).

**Sıradaki adım:** Aşama 2 (Rattle sürümünü kanıtsız yazmak), proje sahibinin onayından sonra başlayacak.
