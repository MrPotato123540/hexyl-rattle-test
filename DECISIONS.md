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

## 2026-12-23: K3'ün tanımı ve `Output` türü

K3 ("dosya terminale komut gönderemez") için bütün çıktı `rattle/src/output.rt` içindeki `Output` türünden geçiyor. Bu türün baytlarına yalnızca kendi yöntemleri dokunabiliyor ve tür değişmezi `Clean bytes`: çıktı, hexyl'in beş sabit renk kodundan ve satır sonu dışında kontrol baytı (0–31 ve 127) taşımayan parçalardan oluşuyor. Böylece K3 tek tek her yazma çağrısında değil, tür değişmezi olarak bir kez kanıtlanıyor. `Clean` bir veri türü olarak tanımlandı; "renk kodları çıkarılınca kalan" ifadesi bu yapıdan doğrudan okunuyor.

## 2026-12-23: K1'in çekirdeği ve G/Ç katmanının kanıtlanmaması

K1, bellekteki bir dilim için hexyl'in bütün çıktısını üreten `render_bytes` fonksiyonu üzerinde kanıtlandı. `run`, girdiyi dosyadan parça parça okuyup aynı adım fonksiyonlarını (`push_header`, `push_full_line`, `push_end`) çağırıyor. `run`'ın standart çıktıya yazdığının `render`'a eşit olduğu, görev tanımındaki G/Ç katmanının teoremi.

Aşama 4'te bütçe kalmasına rağmen G/Ç katmanını kanıtlamaya girişmedim ve Aşama 5'e geçtim. Gerekçeler:

- Rattle'ın standart kütüphanesinde `File`'dan okuma `#[unconfined]` olan `Read` yolundan geçiyor ve okunan baytlar hakkında hiçbir sözleşme taşımıyor. Kanıt için bütün girdiyi ve çıktıyı günlüklü sistem çağrılarına (`io::read`, `io::write`, dosya açma) taşımak, her G/Ç fonksiyonuna `always io` sözleşmesi yazmak, 8 KiB'lık okuma tamponu için bir model kurmak ve `--skip`/`--length` ile argümanların ayrıştırılmasının işlevsel tanımını yazmak gerekiyor. Bu, şimdiye kadarki bütün kanıtlardan büyük bir iş ve sonucu belirsiz.
- Görev tanımı Aşama 5'te deneylerden kısılmamasını istiyor; 9.1–9.3 deneyleri onlarca kanıtlı derleme gerektiriyor.
- G/Ç katmanı test edildi: Aşama 2'de ve her kanıt adımında kanıtsız derleme 1.196 sabit ve 100.000 rastgele durumda hexyl'le bayt bayt aynı çıktı verdi.

Raporda "G/Ç katmanı kanıtlanmadı, test edildi" yazılacak. Proje sahibi isterse bu iş Aşama 5'ten sonra kalan bütçeyle denenebilir.

## 2026-12-23: Aşama 5 deneylerinin düzeni

- **Dondurma:** Görev tanımı testlerin ve sözleşmelerin `git tag deney-donduruldu` ile işaretlenmesini istiyor. Dosya ve dal adlarının İngilizce olması kuralı yüzünden etiketin adı `experiment-frozen` oldu ve `phase4-proofs` dalının son commit'ine (`dd6c033`) kondu. Bu bulut ortamının vekil sunucusu etiket göndermeye izin vermediği için etiket yalnızca yerel kopyada var; GitHub'da dondurma noktası bu commit'in kendisi. `git diff dd6c033 -- rattle tests bench/compare.py` ile sonradan hiçbirinin değişmediği görülebilir. O commit'ten sonra `rattle/specs/`, `rattle/src/` içindeki sözleşmeler, `rattle/proofs/Examples.antt`, `tests/` ve `bench/compare.py` değiştirilmedi.
- **Hatalar dalda değil yamada:** Her hata, zararsız değişiklik ve sözleşme bozma `bench/mutations/` altında bir yama dosyası. `.github/workflows/experiment-batch.yml` her yamayı Actions'ta ayrı bir işte, temiz bir kopyaya uyguluyor. Böylece hatalı kod hiçbir dala commit'lenmiyor; görev tanımındaki "bütün hatalar geri alınır" kuralı kendiliğinden sağlanıyor ve proje sahibinin istediği gibi en sonda atılacak hata dalı da oluşmuyor. Yama dosyaları deneyin tekrarlanabilmesi için depoda kalıyor; programın kendi kaynağında hatalı kod yok.
- **B'nin yerine hexyl:** Rust tarafının hataları hexyl v0.17.0'ın kendi kaynağına uygulanıyor. "Rust birim testleri" sütunu hexyl'in `cargo test --lib` (10 test) ve `cargo test --bins` (5 test) sonuçları, "hexyl'in kendi testleri" sütunu `cargo test --test integration_tests` (41 test) sonucu.
- **H10 için iki biçim:** `--length` sınırında bir bayt fazla okumayı en doğal biçimiyle `length + 1` olarak yazdım (H10). Rattle bu toplamanın taşmayacağını kanıtlamayı istediği için kanıt anlamı değil taşmayı yakalayabilir. Bunu ayırmak için aynı hatayı taşmayan `wrapping_add(1)` ile de denedim (H10w).
- **9.2 yalnızca Rattle'da:** Zararsız değişikliklerin sorusu kanıtın bakım maliyeti olduğu için Z1–Z3 yalnızca Rattle sürümüne uygulandı.
- **S1'in kapsamı:** K1'i "çıktının uzunluğu aynı" diye zayıflatmak için yalnızca `render_bytes`'ın sözleşmesini değiştirdim. Yardımcı fonksiyonların sözleşmeleri tam kaldı. Hepsini uzunluğa indirmek, neredeyse bütün K1 kanıtını yeniden yazmak demek; bu yüzden denenmedi ve raporda bu sınırla anılacak.
