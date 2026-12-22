# ENVIRONMENT.md — Aşama 0: Ortam ve fizibilite

Bu belge, hexyl'in seçili bir bölümünü Rattle ile yeniden yazma projesinin başlangıç koşullarını kaydeder. Görev tanımının ikinci sürümüne (`DUET_GOREV_v2.md`) göre güncellendi. Burada yazan her sayı, aynı klasördeki `raw/machine.txt` dosyasındaki ham çıktıdan ya da adı verilen belgeden alınmıştır. Ölçüm 22 Aralık 2026'da, Claude Duet'in bu görev için açtığı bulut makinesinde yapıldı.

## 1. Sabitlenen sürümler

| Bileşen | Sabit nokta | Tam commit kimliği | Not |
|---|---|---|---|
| hexyl | `v0.17.0` etiketi | `8eb6d4771ce1ec7af65d06bd335457783b77d557` | Commit mesajı "Bump version to v0.17.0", tarih 14 Şubat 2026. `Cargo.toml` en az Rust 1.88 istiyor. |
| Rattle | `3237c1496` | `3237c1496bb7566637d2bacf51c67d8c984d4e56` | Commit mesajı "Initial release", tarih 17 Aralık 2026. Bugün deponun `main` dalı da tam olarak bu commit'te duruyor, yani sabitlediğimiz sürüm yayımlanan tek sürüm. |
| Rust (B sürümü ve A'nın derlemesi için) | `1.97.0` | `rustc 1.97.0 (2d8144b78 2026-07-07)` | Makinede kurulu kararlı sürüm bu. hexyl'in istediği 1.88'in üstünde olduğu için bunu seçtim ve proje boyunca değiştirmemeyi öneriyorum. |
| Rust (yalnızca Rattle'ı kaynaktan kurarken) | `nightly-2026-08-15` | `antt/rust-toolchain.toml` dosyasından | Bu sürüm yalnızca derleyicinin kurulumunda kullanılır, ölçümlere girmez. |
| Bazel | `9.3.1` | `rattle/.bazelversion` ve `rattle/tests/outside/.bazelversion` | Rattle, Bazelisk'in `bazel` adıyla kurulmasını istiyor. |

## 2. Bu makine ve Rattle'ın istedikleri

| Özellik | Bu makine | Rattle'ı çalıştırmak için | Rattle'ı kaynaktan derlemek için | Durum |
|---|---|---|---|---|
| Mimari ve işletim sistemi | x86_64, Ubuntu 24.04.5 LTS, çekirdek 6.18.44 | x86-64 Linux | x86-64 Linux | Uygun |
| İşlemci | Intel Xeon @ 2.10GHz, 4 çekirdek, çekirdek başına 1 iş parçacığı | — | README'ye göre 12 çekirdekte 4-6 saat | Çalıştırmak için uygun, kaynaktan derlemek için yavaş |
| AVX2 ve x86-64-v3 | avx, avx2, bmi1, bmi2, f16c, fma, abm (lzcnt), movbe ve xsave var; AVX-512 de var | AVX2 | AVX2 | Uygun |
| Bellek | 16.473.332 kB, yani yaklaşık 15,71 GiB; takas alanı yok | 16 GiB | 32 GiB | Çalıştırmak için sınırda, derlemek için yetersiz |
| Disk | `df` boş alan olarak 64.435.204.096 bayt (yaklaşık 60 GiB) gösteriyor | Yaklaşık 10 GB | Belirtilmemiş; testler için 100 GB | Kâğıt üzerinde uygun, ama bu oturumun disk hakkı `df`'nin gösterdiğinden küçük olabilir |
| Ağ | Bkz. 3. bölüm | Ağ erişimi gerekli | Ağ erişimi gerekli | **Engel var** |
| Araçlar | git 2.43.0, gh 2.89.0, gcc 13.3.0, clang 18.1.3, make 4.3, Python 3.13.18, rustup 1.28.2 | gcc ve Bazelisk | rustup, Bash 4.4+, coreutils 8.31+ | Bazel ve hyperfine kurulu değil |

İşlemci bayrakları, Rattle'ın tehdit modelinin varsaydığı x86-64-v3 düzeyini karşılıyor. Bu bölümdeki her değer `raw/machine.txt` dosyasında ham hâliyle duruyor.

## 3. Ağ erişimi ve bunun anlamı

Bu oturumun ağ ayarları, Rust ve Python paketlerinin sunucularına (index.crates.io, static.rust-lang.org, pypi.org) izin veriyor. Buna karşılık Bazel'in modül kaydı olan `bcr.bazel.build` ve Bazel'in indirme sunucusu `releases.bazel.build`, oturumun ağ katmanı tarafından reddedildi. GitHub'daki Bazelisk sürümler sayfası da bu oturumdan 403 yanıtı verdi. Ağ katmanı hangi adreslerin açık olduğunu tek tek denememi istemediği için başka adres denemedim.

Bunun sonucu açık: Rattle'ın kanıtlı derlemesi Bazel'e bağlı olduğundan bu makinede yapılamaz. Kanıtsız derleme (`rattle build --unproved`) Bazel olmadan çalışabiliyor, ama README'deki örnekte standart kütüphanenin derlenmiş `.rti` dosyaları yine önce Bazel ile üretiliyor. Bu yüzden ağ ayarı değişmedikçe bu makinede Rattle ile ilgili hiçbir şeyi çalıştıramam.

Bir de makinenin kalıcılığı var. Bu bulut makinesi bir süre boşta kalınca geri alınıyor ve diskteki dosyalar gidiyor. Dört ila altı saat süren bir derleme burada güvenle yürütülemez.

## 4. Kullanıcının deposu

`MrPotato123540/hexyl-rattle-test` herkese açık ve şu an tamamen boş; içinde hiç commit yok. Bu oturum depoyu okuyabiliyor, ama yazamıyor: depoyu oturuma bağlamaya çalıştığımda GitHub, Claude'un bu depoya erişimi olmadığını söyledi. Yazabilmem için Claude GitHub uygulamasının bu depoya kurulması gerekiyor. Aynı izin, Actions çalıştırmalarının günlüklerini ve çıktılarını okumam için de gerekli.

## 5. Okunan belgeler ve sonraki aşamalar için notlar

Görev tanımındaki `tests/programs/cat` ve `tests/outside` yolları deponun kökünde değil, `rattle/tests/` altında. Belgeleri bu yollarla okudum.

- **`README.md` ve `rattle/README.md`**: Rattle bakımı yapılmayan bir araştırma ön izlemesi ve katkı kabul etmiyor. İddialar burada hedef olarak yazılmış: debug derlemede Rust'tan 10 kat hız, düzenlemeden çalışan dosyaya 100 ms altı ve LLVM O3 ile yarışan bir O3 arka ucu. Kanıtlı ilk derleme mantığı ve standart kütüphaneyi denetliyor ve 12 çekirdekte yaklaşık 5 dakika sürüyor. `--unproved` derlemeleri için hiçbir güvence verilmiyor.
- **`rattle/docs/GUIDE.md`**: Bir crate'in kodu `src/`, tanımları `specs/`, kanıtları `proofs/` altında durur. `proved = False` kanıtları atlar ve kanıtlı bir crate böyle bir crate'e bağımlı olamaz. Toplama ve çıkarma gibi işlemler, çalışma zamanı denetimi yerine kanıt yükümlülüğü doğurur. `include_bytes!`, yordamsal makrolar ve paket yöneticisi yok. Çalıştırılabilir dosyalarda satır tablosu yok; bu, görev tanımının Ö1 için öngördüğü adalet ayarını doğruluyor.
- **`rattle/docs/THREAT_MODEL.md`**: Kanıt, kaynak kodun değil, ön ucun ürettiği ara gösterimin (MIR) hakkındadır ve ön uç güvenilir kabul edilir. Belge, ön ucun bazı programları sessizce yanlış derlediğini açıkça söylüyor. Aksiyomlar `NAME.verdict.axioms` dosyasına yazılıyor; kural 4'teki denetimi bu dosyadan yapacağız. Bilinen açıklardan biri bayat önbellek; bu yüzden kütüphane değiştiğinde önbellekleri silmek gerekiyor.
- **`rattle/tests/programs/cat`**: G/Ç sözleşmesinin örneği. `always io { specs.Own specs.Copying io.log }` ile programın yalnızca okuma ve yazma çağrıları yaptığını, `ensures io { specs.Exits ... }` ile de çıkış durumunun neyi ifade ettiğini söylüyor. 4096 baytlık tampon kullanıyor. G/Ç katmanı kanıtı için en yakın kalıp bu.
- **`rattle/tests/outside`**: Rattle'ı başka bir Bazel modülünden kullanmanın yolu. `MODULE.bazel` içinde `bazel_dep(name = "rattle")` ve Rattle klasörünü gösteren bir `local_path_override` yeterli.
- **`skills/`**: İki beceri var (`rattle` ve `antt`). Rattle becerisi, kanıtı `bazel run //PAKET:AD.dev` ile adım adım ilerletmeyi, "yirmi ve daha fazla deneme"yi olağan saymayı ve sözleşmeyi zayıflatmamayı öğütlüyor. Bu, görev tanımının 5. kuralıyla örtüşüyor.
- **`antt/docs/primer.md`**: 1279 satırlık bu belgenin yalnızca bölüm başlıklarını ve giriş kısmını okudum. Taktikler ve aritmetik tuzakları gibi bölümleri Aşama 3'te kanıta başlarken okuyacağım.

## 6. Benzer çalışmalar ve farkımız

### GitHub aramaları

GitHub'da `rattle hexyl` araması yalnızca bu projenin kendi deposunu buldu. `rattle hexdump`, `rattle xxd` ve `rattle hex viewer` aramaları sonuç vermedi. Rattle dosyalarında `hexyl` ya da `hexdump` geçen kod da bulunamadı. Bildiğimiz kadarıyla hexyl'in ya da başka bir hex görüntüleyicinin Rattle sürümü henüz yok.

En yakın işler, onaltılık metin kodlayan iki kütüphanedir: `jiayaoqijia/hex-rattle` (Rust'taki `hex` crate'inin işlevleri) ve `iluebbe/coilback` (açıklamasına göre "kodlananı çözmek aynısını verir" kanıtıyla Hex ve Base64). İkisi de terminal görüntüleyicisi değildir.

### Görev tanımındaki önceki çalışmaların doğrulanması

Her birini açtım ve görev tanımındaki özetle karşılaştırdım. Depoları 22 Aralık 2026'da, yayımlandıkları son commit'te okudum.

| Çalışma | Görev tanımındaki özet | Doğrulama | Eksik ya da düzeltilmesi gereken |
|---|---|---|---|
| **RattleProof** (wpnews.pro özeti ve rattleproof.ai, 20 Aralık 2026) | İzin denetleyicisi kanıtlanmış, Rust ikiziyle kıyaslanmış, 11 hatanın 11'i reddedilmiş | Doğru | 10 özelliğin 9'u kanıtlanmış; belirlenimcilik zayıf, sıra bağımsızlığı kısmen kanıtlanmış. Rattle sürümü Rust ikizinden %19,7 hızlı ve çıktıları bayt bayt aynı, ama ikiz kendi yazdıkları bir program, popüler bir araç değil. Maliyet yalnızca üç modelin birer koşusu için "tahmini" dolar olarak verilmiş; teorem başına maliyet yok. Ayrıca spesifikasyona 12 denemelik bir saldırı turu yapmışlar. Kod GitLab'de, Apache-2.0. |
| **weklund/rattle-bench** (MIT lisanslı) | Derleme ve çalışma hızı, 8 hatanın 8'i yakalanmış | Doğru | Sekiz deneme, küçük ayrı programlarda genel hata türleridir (dizi dışı erişim, taşma, sıfıra bölme, yanlış `ensures`, kanıt deliği, bitmeyen döngü, ham işaretçi, çağıranın ön koşulu bozması); gerçek bir programa eklenmiş hatalar değildir. Aynı depo, tehdit modelindeki yanıltıcı `Some LIMIT` sözleşmesinin kanıttan geçtiğini de yeniden üretmiş. 613 satırlık bir Rust komut satırı aracını değiştirmeden derlemiş, ama kanıtlı derlemede 11 fonksiyon kanıtlanamamış. |
| **iiviie/rattle-vs-rust** (lisans dosyası yok) | 21 programda hız ve derleme süresi | Doğru | Özette eksik bir şey var: iki küçük fonksiyona (bir süzgeç ve bir arama) üç hata ekleyip Rattle'ın üçünü de reddettiğini göstermişler. |
| **johnpyp/rattle-libs** (`MIT OR Apache-2.0`) | ripgrep ve Tokei taşınmış, README'sinde Rust asıllarıyla kıyas yok | Kısmen doğru | Ana README'de kıyas sonucu yok, ama her iki örneğin kendi klasöründe asıllarına karşı davranış karşılaştırma, ripgrep'in kendi test takımını çalıştırma ve hız ölçme betikleri var. Önemli fark şu: iki taşıma da `proved = False` ile, yani kanıtsız derleniyor. README'leri bazı durumlarda asıllarından farklı çıktı verebileceklerini açıkça yazıyor. |
| **Rattle issue #369** (amarjeetsinghyd, 20 Aralık 2026, açık, yanıt yok) | Yapay zekânın yazdığı zayıf sözleşmeler kanıttan geçiyor | Doğru | Bir ticaret motorundan alınan küçük bir durum makinesini bir yapay zekâ ajanı yazıp kanıtlamış. Yazar koda üç hata eklemiş; biri yakalanmış, ikisi sözleşmeler ilgili alanları kısıtlamadığı için yeşil derlemeden geçmiş. |

### Farkımız hâlâ geçerli mi?

Görev tanımı farkımızı dört parçanın bir arada olması olarak tanımlıyor. Parça parça baktığımda sonuç şu:

1. **Popüler bir araçla bayt bayt aynı çıktı:** Popüler araçların taşınması yapılmış (ripgrep ve Tokei), ama kanıtsız ve asıllarından bilerek ayrılan yerleri var. Popüler bir aracın kanıtlı ve bayt bayt aynı bir sürümüne rastlamadım. Bu parça geçerli.
2. **İşlevsel kanıt ("hiçbir bayt kaybolmaz"):** RattleProof işlevsel değişmezler kanıtlamış, hex kodlayıcılar da gidiş-dönüş kanıtı yapmış. İnsanın okuduğu, satırlara bölünmüş ve kısaltılmış bir ekran çıktısı için böyle bir kanıta rastlamadım. Bu parça geçerli, ama türü yeni değil.
3. **Teorem başına dolar maliyeti:** Hiçbir çalışmada teorem başına maliyet yok. RattleProof yalnızca model başına birer koşunun tahmini maliyetini vermiş. Bu parça en güçlü farkımız.
4. **Sözleşmenin kendisini sınayan deney:** Burada artık öncüller var. Issue #369 zayıf sözleşmelerin kod hatalarını kaçırdığını üç örnekle göstermiş; weklund yanıltıcı sözleşme tuzağını yeniden üretmiş; RattleProof spesifikasyona saldırı turu yapmış. Bizim 9.3 deneyimiz sözleşmeyi bilerek zayıflatıp hangi denetimin (tanım örnekleri, K2, A ile karşılaştırma, insan okuması) neyi yakaladığını sistemli olarak ölçüyor. Bu yine katkıdır, ama "ilk" değildir; raporda #369'u bu deneyin çıkış noktası olarak anmamız gerekir.

Sonuç olarak dört parçanın bir arada olması, bildiğimiz kadarıyla hâlâ başka bir yerde yok. Ama 4. parçayı yeni bir fikir olarak değil, var olan gözlemlerin sistemli bir ölçümü olarak sunmalıyız.

## 7. Derleyiciyi edinme yolları

Anthropic derlenmiş derleyici yayımlamıyor. İki yol var ve ikisini de henüz uygulamadım.

**Yol 1 (önerim, senin de tercihin): Kendi depomuzda GitHub Actions ile kaynaktan derlemek.** Depo herkese açık olduğu için Actions dakikaları ücretsiz. `CS21B043/rattle-bench` README'sine göre aynı commit, ücretsiz bir GitHub makinesinde (4 vCPU, 15 GiB) tek seferde 3 saat 59 dakikada derlenmiş. Bu depo, bir işin 6 saat sınırına takılmamak için derlemeyi birbirini izleyen en çok altı işe bölüyor ve her işin başında 24 GiB'lık bir takas dosyası açıyor. `iiviie/rattle-vs-rust` de derlemeyi parçalara bölen ayrı bir iş akışı kullanıyor. Biz kendi iş akışımızı yazarız, sonunda çıkan `rattle` dosyasının SHA-256 değerini topluluğun yayımladığı `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` değeriyle karşılaştırırız. Aynı çıkarsa, kimsenin dosyasını indirmeden derlemenin tekrarlanabildiğini de göstermiş oluruz.

**Yol 2: Topluluğun derlediği dosyayı indirmek.** `CS21B043/rattle-bench` deposunun `rattle-3237c1496` sürümünde bu dosya var. README'ye göre imzasız ve resmî değil, ama Decryptu'nun bağımsız derlemesiyle ve en az altı başka bağımsız derlemeyle bayt bayt aynı. Bu yol dört saat kazandırır, ama bu makinenin Bazel engelini çözmez: kanıtlı derleme için Bazel yine gerekir. Ayrıca bu oturumdan GitHub sürüm dosyalarının indirilip indirilemeyeceğini denemedim.

Her iki yolda da Rattle'ı burada değil Actions'ta çalıştırmak gerekiyor. Bu yüzden önerim, derleyiciyi Actions'ta bir kez kurup önbellekte tutmak ve sonraki aşamalardaki kanıtlı derlemeleri ve ölçümleri de aynı makine türünde, aynı iş içinde sırayla çalıştırmak. Paylaşımlı makinelerde ölçüm gürültülü olur; görev tanımının istediği gibi her ölçümü 10 kez alıp ortanca, en küçük ve en büyük değeri vereceğiz ve farklı çalıştırmaların sayılarını birbirine karıştırmayacağız.

## 8. Harcama

Aşama 0'ın harcamasını göremiyorum. Ayarlar > Kullanım sayfasındaki değeri bana yazarsan `COST.csv` dosyasına eklerim.
