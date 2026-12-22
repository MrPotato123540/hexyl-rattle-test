# Durum

**Son güncelleme:** 2026-12-23 (Aşama 5 sonu)

Aşama 0 tamamlandı; belgeleri `docs/phase0/` altında.

Rattle derleyicisi, `anthropics/rattle` commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`'dan GitHub Actions üzerinde kaynaktan derlendi. Çalıştırma 51065885581 (ikinci deneme) tek işte, 298 dakikada bitti; 4. ve 5. aşamalar bayt bayt aynı çıktı. Çıkan `rattle` dosyasının SHA-256 değeri `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` ve topluluğun yayımladığı değerle aynı. Derleme günlüğü `results/raw/build-rattle-run51065885581-attempt2.log` dosyasında; derleyici paketi o çalıştırmanın `rattle-compiler` çıktısında 90 gün saklanıyor.

Aşama 1 tamamlandı: Rattle sürümünün neyi yapacağı `SPEC.md` dosyasında, karşılaştırma düzeni `bench/` altında.

Aşama 2 tamamlandı. Rattle sürümü `rattle/src/` altında sıfırdan yazıldı: `render.rt` satırları hexyl'in metnine çeviriyor ve hiç G/Ç yapmıyor, `main.rt` argümanları ve girdiyi okuyor. Kod, `.github/workflows/rattle-unproved.yml` iş akışında kendi derlediğimiz derleyiciyle `rattle build --unproved` ile derlendi (C sürümü) ve aynı işte derlenen hexyl v0.17.0 (A) ile karşılaştırıldı. Çalıştırma 51142204109'da sabit takımın 1.196 durumunda ve 100.000 rastgele durumda (tohum 20261222) hiç fark çıkmadı. Ham sonuçlar `results/raw/phase2_*` dosyalarında.

Aşama 3 tamamlandı. Kanıtlı derleme `.github/workflows/rattle-proved.yml` iş akışında Bazel ile çalışıyor. Dört teorem aksiyomsuz kanıtlandı: K0 bellek güvenliği (çalıştırma 51152008977), K3 dosyanın terminale komut gönderememesi (51155295495), K1 çekirdeğin çıktısının `render` tanımına eşit olması (51169098950) ve K2a kısaltma kapalıyken `decode(render) = girdi` (51176176454). Ayrıntılar ve maliyetler `PROOF_LOG.md` ve `COST.csv` dosyalarında. Her adımda kanıtsız derleme hexyl'le karşılaştırıldı ve fark çıkmadı. `run`'ın standart çıktıya yazdığının `render`'a eşit olduğu (G/Ç katmanı) henüz kanıtlanmadı, testle doğrulandı.

Aşama 4 tamamlandı. K2b, kısaltma açık ve konum sütunu görünürken `decode_squeezed(render) = girdi`, aksiyomsuz kanıtlandı (çalıştırma 51185538897, yaklaşık 8 $). G/Ç katmanı kanıtlanmadı, test edildi; gerekçesi `DECISIONS.md` dosyasında.

Aşama 5 tamamlandı. Testler, sözleşmeler ve tanımlar `dd6c033` commit'inde donduruldu. 9.1'de 13 hatalı sürümün 12'sinde kanıt durdu; durmayan H10w kanıtlanmamış G/Ç katmanında ve onu testler yakaladı. 9.2'de üç zararsız değişiklikten ikisi kanıtı kırdı ve ikisi de birer denemede onarıldı. 9.3'te zayıflatılan iki sözleşme (S1, S3) yeşil kaldı. Yan ölçümler (Ö5–Ö9) bitti. Sonuçlar `REPORT.md` dosyasında, ham çıktılar `results/raw/phase5/` altında; deney iş akışları `.github/workflows/experiments.yml` ve `measurements.yml`.

Son adım: PR #1–#6 sırayla, merge commit ile main'e birleştirildi; main'in geçmişi yeniden yazılmadı ve main'in içeriği `phase5-experiments` dalınınkiyle aynı. Hata deneyindeki bozuk kod hiçbir dala girmediği için main'de de yok; yalnızca `bench/mutations/` altında deneyin yama dosyaları var.

**Kalan:** main dışındaki altı dal (`derleyici-actions`, `phase1-reference`, `phase2-unproved`, `phase3-proofs`, `phase4-proofs`, `phase5-experiments`) bu bulut ortamından silinemedi, çünkü vekil sunucu dal silmeye izin vermiyor. Proje sahibinin GitHub'daki dallar sayfasından silmesi gerekiyor.
