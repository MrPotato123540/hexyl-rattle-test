# Kararlar

Bu dosya, kapsamı, sözleşmeleri ve projenin kurallarını değiştiren kararları gerekçeleriyle kaydeder.

## 2026-12-22: Lisans ve telif satırı

Depo, hexyl'in kendi lisans seçeneği olan `MIT OR Apache-2.0` ile lisanslandı. Bu karar görev tanımının ikinci sürümünde verildi. `LICENSE-MIT` dosyasındaki telif satırı "Copyright (c) 2026 hexyl-rattle-test contributors" olarak yazıldı. Proje sahibi önce kendi GitHub kullanıcı adını düşündü, ama başkasına ait bir projenin sahibi gibi görünmek istemediği için genel adı seçti. Bu satır yalnızca bu depoda yeni yazılan kodu kapsar; hexyl'in lisans metinleri `THIRD_PARTY_LICENSES.md` dosyasında olduğu gibi duruyor.

## 2026-12-22: Rattle derleyicisini edinme yolu

Rattle derleyicisi, bu deponun GitHub Actions iş akışıyla `anthropics/rattle` commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`'dan kaynaktan derlenecek (görev tanımındaki Yol 1). Gerekçe: kimsenin imzasız derlenmiş dosyasına güvenmek gerekmiyor. Çıkan dosyanın SHA-256 değeri, topluluğun yayımladığı değerle yalnızca karşılaştırılıyor; o dosya indirilmiyor.

## 2026-12-22: Rattle işleri Actions üzerinde çalışacak

Aşama 0'da kullanılan bulut makinesinin ağ ayarları Bazel'in sunucularına izin vermediği için Rattle'ın kanıtlı derlemeleri ve ölçümleri bu deponun Actions makinelerinde yapılacak. Ayrıntılar `docs/phase0/ENVIRONMENT.md` dosyasında.

## 2026-12-22: İngilizce dosya ve dal adları, sonunda yalnızca `main`

Proje sahibinin isteğiyle depodaki dosya, klasör ve dal adları İngilizce yapıldı; belgelerin içeriği şimdiki dilinde kalıyor. Proje sonunda depoda yalnızca `main` dalı kalacak: proje sahibi bir dalın PR'ını birleştirdikten sonra o dal silinecek. Yeni dallar baştan İngilizce adla açılacak.

| Görev tanımındaki ad | Depodaki ad |
|---|---|
| `ORTAM.md` | `docs/phase0/ENVIRONMENT.md` |
| `LISANS_NOTLARI.md` | `docs/phase0/LICENSE_NOTES.md` |
| "devam edelim mi?" özeti (`DEVAM_OZETI.md`) | `docs/phase0/PHASE0_SUMMARY.md` |
| `raw/makine.txt` | `docs/phase0/raw/machine.txt` |
| `docs/asama0/` | `docs/phase0/` |
| `KARARLAR.md` | `DECISIONS.md` |
| `MALIYET.csv` | `COST.csv` |
| `DURUM.md` | `STATUS.md` |
| `BULGULAR.md` | `FINDINGS.md` |
| `KANIT_GUNLUGU.md` | `PROOF_LOG.md` |
| `RAPOR.md` | `REPORT.md` |
| `derleyici-actions` dalı | `compiler-actions` (Rattle derlemesi bittikten sonra) |

`SPEC.md`, `README.md`, `rust-min/`, `rattle/`, `bench/` ve `results/raw/` zaten İngilizce olduğu için değişmiyor. Dal, sürmekte olan derlemeyi bozmamak için derleme bittikten sonra yeniden adlandırılacak.

## 2026-12-22: Claude katkıda bulunan olarak anılabilir

Görev tanımının 9. kuralı commit'lerde Claude imzası olmamasını istiyordu. Proje sahibi bu depo için bu kuralı değiştirdi: Claude bu projede katkıda bulunan olarak anılabilir. Bundan sonraki commit'ler `Co-Authored-By: Claude <noreply@anthropic.com>` satırını taşıyabilir; satırda model adı ya da sürümü yazmaz. Commit'lerin yazarı proje sahibi olarak kalır. README'deki yapay zekâ notu Claude'un katkıda bulunan olduğunu da söylüyor. Daha önce gönderilmiş commit'ler yeniden yazılmadı. Aynı gün alınan bir başka kararla commit mesajları, PR başlıkları ve açıklamaları da artık İngilizce yazılıyor.

## 2026-12-22: Claude, depoda katkıda bulunan olarak görünür (düzeltme)

Proje sahibi bir önceki kararı düzeltti: Claude'un yalnızca commit mesajındaki bir satırla değil, GitHub deposunun katkıda bulunanlar listesinde görünmesini istiyor. GitHub bu listeyi commit yazarlarından oluşturduğu için bundan sonraki commit'lerin yazarı Claude (`Claude <noreply@anthropic.com>`) oluyor. Commit'ler PR olarak açılıyor ve proje sahibi kendi hesabıyla birleştiriyor. Bu yüzden `Co-Authored-By` satırına artık gerek yok. Daha önce gönderilmiş commit'ler yeniden yazılmadı; onların yazarı proje sahibi olarak kalıyor.

## 2026-12-22: B sürümü (bağımlılıksız Rust) çıkarıldı

Görev tanımı, hexyl'in seçili bölümünü dış kütüphane kullanmadan Rust ile yeniden yazan bir B sürümü öngörüyordu. Proje sahibi Aşama 1'in başında bu sürümü çıkardı. Gerekçesi şu: B'nin cevaplayacağı sorular hexyl'in kendi çıktılarıyla cevaplanabilir; dış kütüphane kullanması bunu değiştirmez ve hexyl tarafında hiçbir şeyin sıfırdan yazılmasına gerek yoktur. Sıfırdan yazılacak tek şey Rattle sürümüdür (D). Bu kararla şunlar değişti:

- B için yazılmış taslak kod depoya hiç gönderilmedi ve gönderilmeyecek.
- B'nin kullanıldığı her karşılaştırma ve ölçüm artık değiştirilmemiş hexyl v0.17.0 (A) ile yapılıyor. A'nın komut satırı ayrıştırıcısı (clap) ve D'nin kapsamı dışında kalan özellikleri de taşıdığı, raporda her sayının yanında bu çekinceyle anılacak.
- 9.1'deki hata ekleme deneyinde Rust tarafının hataları, atılacak bir dalda hexyl'in kendi koduna eklenecek ve hexyl'in kendi testlerine ve rastgele karşılaştırmaya karşı çalıştırılacak. Aynı anlamla eklenemeyen bir hata "uygulanamaz" olarak kaydedilecek.
- Satır sayısı karşılaştırmaları A'nın ilgili kodu ile D arasında yapılacak.

Aşama 0 belgelerinde B'den söz eden yerler o günün kaydı olarak değiştirilmeden bırakıldı.

## 2026-12-22: Rattle sürümünün yapısı ve kanıtsız derlemesi

Rattle sürümü iki dosyaya bölündü. `rattle/src/render.rt` hiç G/Ç yapmadan bir satırı ya da girdinin sonunu hexyl'in metnine çeviriyor; Aşama 3'teki K1, K2 ve K3 kanıtları bu dosyanın fonksiyonları üzerine kurulacak. `rattle/src/main.rt` argümanları okuyor, girdiyi 8 KiB'lık bir tamponla okuyup tam satırlara bölüyor ve çıktıyı 8 KiB biriktirip yazıyor; bu boyutlar hexyl'in `BufReader` ve `BufWriter` varsayılanlarıyla aynı. G/Ç yapan fonksiyonlar şimdilik `#[unconfined]` işaretli ve hiçbir fonksiyonda sözleşme yok; sözleşmeler Aşama 3'te yazılacak.

`--skip`, dosyada da standart girdide de baytları okuyup atarak uygulanıyor. hexyl dosyada ileri sarıyor, ama `SPEC.md` 10. bölümde gösterildiği gibi çıktı iki yolda da aynı.

Bazel bu bulut makinesinde çalışmadığı için C sürümü `.github/workflows/rattle-unproved.yml` ile derleniyor. İş akışı derleyiciyi kendi 51065885581 numaralı çalıştırmamızın çıktısından alıyor ve SHA-256 değerini denetliyor; Rattle'ın kütüphanesini Rattle'ın kendi Bazel kurallarıyla kanıtsız derliyor, ardından C'yi ve hexyl v0.17.0'ı derleyip ikisini karşılaştırıyor.
