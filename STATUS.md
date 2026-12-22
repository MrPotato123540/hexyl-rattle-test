# Durum

**Son güncelleme:** 2026-12-22 (Aşama 2 sonu)

Aşama 0 tamamlandı; belgeleri `docs/phase0/` altında.

Rattle derleyicisi, `anthropics/rattle` commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`'dan GitHub Actions üzerinde kaynaktan derlendi. Çalıştırma 51065885581 (ikinci deneme) tek işte, 298 dakikada bitti; 4. ve 5. aşamalar bayt bayt aynı çıktı. Çıkan `rattle` dosyasının SHA-256 değeri `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` ve topluluğun yayımladığı değerle aynı. Derleme günlüğü `results/raw/build-rattle-run51065885581-attempt2.log` dosyasında; derleyici paketi o çalıştırmanın `rattle-compiler` çıktısında 90 gün saklanıyor.

Aşama 1 tamamlandı: Rattle sürümünün neyi yapacağı `SPEC.md` dosyasında, karşılaştırma düzeni `bench/` altında.

Aşama 2 tamamlandı. Rattle sürümü `rattle/src/` altında sıfırdan yazıldı: `render.rt` satırları hexyl'in metnine çeviriyor ve hiç G/Ç yapmıyor, `main.rt` argümanları ve girdiyi okuyor. Kod, `.github/workflows/rattle-unproved.yml` iş akışında kendi derlediğimiz derleyiciyle `rattle build --unproved` ile derlendi (C sürümü) ve aynı işte derlenen hexyl v0.17.0 (A) ile karşılaştırıldı. Çalıştırma 51142204109'da sabit takımın 1.196 durumunda ve 100.000 rastgele durumda (tohum 20261222) hiç fark çıkmadı. Ham sonuçlar `results/raw/phase2_*` dosyalarında.

**Sıradaki adım:** Aşama 3 (`specs/` tanımları ve K0, K3, K1, K2a kanıtları), proje sahibinin onayından sonra başlayacak. Görev tanımına göre tanımlar kanıta başlamadan önce proje sahibine gösterilecek.
