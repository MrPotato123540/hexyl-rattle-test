# Rattle derleyicisi nasıl derlendi

Anthropic, Rattle'ın derlenmiş bir sürümünü yayımlamıyor. Bu depodaki bütün derlemeler ve kanıtlar, derleyicinin bu depoda kaynaktan derlenmiş kopyasıyla yapıldı.

- **Kaynak:** `anthropics/rattle`, commit `3237c1496bb7566637d2bacf51c67d8c984d4e56` ("Initial release", 17 Aralık 2026).
- **Nerede:** `.github/workflows/build-rattle.yml`, GitHub Actions'ın ücretsiz `ubuntu-24.04` makinelerinde. Rattle'ın kendi kurulum betiği 12 çekirdekte 4–6 saat sürüyor; bu makinelerde 4 çekirdek var ve bir iş en çok 6 saat çalışabiliyor. Bu yüzden iş akışı kurulumu aşamalara bölüp bir çalıştırmanın kaldığı yerden devam edebilmesini sağlıyor (`tools/bootstrap-resumable.sh`). Bu iş akışı ve betikler [CS21B043/rattle-bench](https://github.com/CS21B043/rattle-bench) deposundan Apache-2.0 lisansıyla uyarlandı; ayrıntılar `THIRD_PARTY_LICENSES.md` dosyasında.
- **Sonuç:** Çalıştırma 51065885581 tek işte, yaklaşık 5 saatte bitti. Rattle'ın kurulumu derleyiciyi kendisiyle iki kez derleyip iki sonucun bayt bayt aynı olmasını şart koşuyor; bu koşul sağlandı. Çıkan `rattle` dosyasının SHA-256 değeri `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` ve topluluğun aynı commit'ten bağımsız olarak derleyip yayımladığı değerle aynı. Hiçbir hazır derleyici indirilmedi.
- **Kayıt:** Derlemenin günlüğü `results/compiler/build-run51065885581.log` dosyasında.

Öteki iş akışları derleyiciyi bu çalıştırmanın çıktısından alıyor ve kullanmadan önce SHA-256 değerini denetliyor. Actions, bir çalıştırmanın çıktılarını en çok 90 gün saklıyor; süre dolunca `build-rattle.yml` elle yeniden başlatılmalı ve öteki iş akışlarındaki `COMPILER_RUN` değeri yeni çalıştırmanın numarasıyla değiştirilmeli.

Rattle'ın kanıtlı derlemesi Bazel 9.3.1 istiyor; iş akışları Bazelisk ile Rattle'ın `.bazelversion` dosyasındaki sürümü kullanıyor.

## Yerelde derlemek

Rattle'ın isterleri: AVX2 destekli x86-64 Linux, derlemek için 32 GiB bellek, `rustup`, `gcc`, Bash 4.4 ve üstü. Bu koşullar varsa:

```bash
tools/build-rattle.sh   # Rattle'ı sabit commit'te indirir, kaynaktan derler ve dist/ altına paketler
```

`rattle/MODULE.bazel`, Rattle'ın kaynağını bu deponun kökündeki `rattle-src/` klasöründe bekliyor. Rattle'ı sabit commit'te oraya indirip derlenen `rattle` dosyasını `rattle-src/rattle/build/` altına koyduktan sonra bu deponun `rattle/` klasöründe:

```bash
bazel build //:hexview   # bütün kanıtları denetler ve kanıtlı programı bazel-bin/hexview olarak derler
```

İş akışları da tam olarak bunu yapıyor; adımlar `.github/workflows/prove.yml` dosyasında.
