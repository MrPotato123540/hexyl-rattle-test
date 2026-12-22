# LISANS_NOTLARI.md — Lisanslar ve alınacak önlemler

Bu notlar, sabitlenen commit'lerdeki lisans dosyaları okunarak yazıldı. Hukuki danışmanlık değildir; bir lisans metninin ne izin verdiğini ve ne istediğini düz bir dille özetler. Senin karar vermen gereken yerleri ayrıca işaretledim.

## 1. hexyl (`v0.17.0`, commit `8eb6d477`)

**Lisans:** hexyl, README'sinde "Apache-2.0 veya MIT, hangisini seçerseniz" diye lisanslanmış. Depoda `LICENSE-APACHE` ve `LICENSE-MIT` dosyaları var. `Cargo.toml` yazar olarak David Peter'ı gösteriyor.

**Ne izin veriyor:** İki lisans da kodu kopyalamaya, değiştirmeye, başka bir dile çevirmeye ve yayımlamaya izin veriyor. Bizim Rattle sürümümüz, hexyl'in `src/lib.rs` dosyasındaki davranışı satır satır izleyeceği için hukuken bir "türev çalışma" sayılabilir. Bu yüzden onu hexyl'in lisansı altında yapılmış bir uyarlama gibi ele almayı öneriyorum.

**Ne istiyor:**
- MIT, telif ve izin metninin kopyalarda yer almasını istiyor. hexyl'in `LICENSE-MIT` dosyasında telif satırı yok; yalnızca izin metni var. Bu yüzden telif sahibini "hexyl'in yazarları" diye anıp her iki lisans dosyasını olduğu gibi kopyalamak en güvenli yol.
- Apache-2.0, lisans metninin bir kopyasının verilmesini, değiştirilen dosyalarda değiştirildiklerine dair belirgin bir not bulunmasını ve kaynaktaki telif ve atıf notlarının korunmasını istiyor. hexyl'de `NOTICE` dosyası yok, yani ek bir atıf dosyasını taşımamız gerekmiyor.

**Dikkat edilmesi gereken iki dosya parçası:** `src/colors.rs` dosyasında hexyl'in kendisine ait olmayan iki tablo var. CP437 tablosu Delan Azabani'nin ISC lisanslı çalışmasından, CP1047 tablosu ise IBM'in Eclipse Public License 1.0 ile lisanslı çalışmasından alınmış. İkisi de kapsam dışındaki karakter tablolarına ait, bu yüzden bunları hiçbir şekilde kopyalamayacağız. Kapsamdaki varsayılan tablo (`⋄`, `•`, `×`, `_`) `src/lib.rs` içinde ve hexyl'in kendi kodu.

**Testler:** `tests/integration_tests.rs` hexyl'in kodudur ve lisansla kopyalanabilir. `tests/examples/hello_world_elf64` ise kaynağı belirtilmemiş, derlenmiş bir ELF dosyası. Test kümesini kendi ürettiğimiz girdilerle kurmayı ve beklenen çıktıları gerçek hexyl'i çalıştırarak üretmeyi öneriyorum. hexyl'in test dosyalarından bir şey alırsak, aldığımız dosyaların başına kaynak ve lisans notu koyarız.

**Bağımlılıklar:** A sürümü (orijinal hexyl) `clap`, `owo-colors` ve `anyhow` gibi kütüphanelere bağlı. Biz A'yı yalnızca ölçüm betiklerinde kaynaktan derleyeceğiz ve derlenmiş hâlini yayımlamayacağız. Yayımlamadığımız sürece bu kütüphanelerin lisans notlarını taşımamız gerekmiyor.

## 2. Rattle (commit `3237c149`)

**Lisans:** Apache-2.0, "Copyright 2026 Anthropic PBC". Kökteki `LICENSE`, `rattle/LICENSE` ve `antt/LICENSE` aynı metin. Kökteki `NOTICE` dosyası ek atıf dosyalarını gösteriyor: `rattle/NOTICE` (1725 satır), `antt/NOTICE.md` ve diğerleri. `third_party` klasörlerindeki kodlar kendi projelerinin lisanslarıyla duruyor.

**Rattle'ın örnek kodunu kopyalamak (örneğin `tests/programs/cat`):** İzin var. Kopyaladığımız ya da uyarladığımız her dosyada başlıktaki iki satırı (`Copyright 2026 Anthropic PBC` ve `SPDX-License-Identifier: Apache-2.0`) korur, altına "bu dosya değiştirildi" notu ekleriz. Depoya Rattle'ın `LICENSE` dosyasının bir kopyasını ve kökteki `NOTICE` metnini koyarız. Kendi yazdığımız sözleşme, tanım ve kanıtlar bizimdir.

**Benchmark sonuçlarını yayımlamak:** Apache-2.0'da ve sabit commit'teki README ile NOTICE dosyalarında, ölçüm sonuçlarının yayımlanmasını kısıtlayan bir hüküm bulamadım. README yalnızca Rattle'ın bakımı yapılmayan bir araştırma ön izlemesi olduğunu, güvenlik denetiminden geçmediğini ve üretimde kullanılmaması gerektiğini söylüyor. Raporda bunu sınırlar bölümünde zaten yazacağız.

**Derlenmiş `rattle` dosyasını yeniden dağıtmak:** Apache-2.0 buna izin veriyor, ama dosyanın yanında lisans metni ve `NOTICE` atıfları da verilmeli. README'ye göre bu dosya AnTT'yi ve musl'u statik olarak içeriyor; musl'un MIT lisansı `rattle/bootstrap/LICENSE-MUSL` dosyasında. Önerim: derlediğimiz derleyiciyi yalnızca Actions önbelleğinde ve geçici çıktı olarak tutmak, GitHub Releases'te yayımlamamak. Yayımlamak istersen yanına `LICENSE`, `NOTICE`, `rattle/NOTICE`, `antt/NOTICE.md` ve `rattle/bootstrap/LICENSE-MUSL` dosyalarını koyar, "commit 3237c1496'dan derlenmiş resmî olmayan sürüm" diye açıkça yazarız.

**Bizim C ve D programlarımızı dağıtmak:** Rattle'ın standart kütüphanesi programlarımıza bağlanıyor ve bu kütüphanenin içinde başka projelerden uyarlanmış parçalar var (`rattle/NOTICE` bunları listeliyor). Derlenmiş programlarımızı yayımlamazsak bu bir yük getirmez. Yayımlarsak Rattle'ın lisans ve NOTICE dosyalarını yanlarına koymak gerekir. Önerim, yalnızca kaynak kodu ve betikleri yayımlamak.

## 3. Örnek depolar ve topluluk derlemesi

- **`CS21B043/rattle-bench`**: Apache-2.0 lisanslı (`LICENSE` dosyası var, telif satırı yok). İş akışlarından fikir alabiliriz; bir dosyayı kopyalarsak başına kaynağı ve Apache-2.0 notunu yazar, değiştirdiğimizi belirtiriz. Depo kendini "resmî olmayan, kişisel proje; Anthropic ile bağlantısı yok" diye tanıtıyor; biz de aynısını yapacağız.
- **`iiviie/rattle-vs-rust`**: Bu depoda lisans dosyası yok. Lisansı olmayan bir kod, varsayılan olarak tüm hakları saklı demektir. Bu yüzden ondan hiçbir kod, iş akışı ya da metin kopyalamayacağız. Yalnızca okuyup bağlantı vererek alıntı yapabiliriz.
- **Topluluğun derlediği `rattle` dosyası (Yol 2)**: Lisans açısından bir engel yok, çünkü Anthropic'in Apache-2.0 lisanslı kodundan derlenmiş. Asıl soru güven: dosya imzasız. Yol 1'i seçersek bu dosyayı hiç indirmeden, yalnızca yayımlanan SHA-256 değerini kendi derlememizle karşılaştırırız.

## 4. Yeni deponun lisansı ve dosyaları (görev tanımının ikinci sürümüne göre kararlaştırıldı)

Görev tanımının ikinci sürümü bu kararları verdi; ben yalnızca nasıl uygulayacağımı yazıyorum.

- **Lisans:** `MIT OR Apache-2.0`, kökte `LICENSE-MIT` ve `LICENSE-APACHE`. Bu, hexyl'in kendi lisans seçeneği; hexyl'den uyarlanan kısımlarla birebir, Rattle'ın Apache-2.0 dosyalarıyla da uyumlu.
- **`THIRD_PARTY_LICENSES.md`:** hexyl'in iki lisans metnini değiştirmeden ve sabit commit'iyle birlikte koyacağım. Rattle sürümü hexyl'in koduna bakılarak yazıldığı için bu, kod kopyalanmasa da yapılacak. hexyl'in `LICENSE-MIT` dosyasında telif satırı olmadığı için kendimden bir telif satırı uydurmayacağım. Bunun yerine metni olduğu gibi aktarıp hexyl'in `Cargo.toml` dosyasındaki yazar bilgisini ("David Peter") ve depo adresini kaynak olarak yazacağım.
- **Rattle dosyaları:** Rattle'ın derleyicisi, kütüphanesi ya da örnek kodundan bir dosya depoya girerse, Rattle'ın `LICENSE` ve `NOTICE` dosyalarını ekleyeceğim; kopyalanan her dosyada Anthropic'in başlık satırlarını koruyup "bu dosya değiştirildi" notu düşeceğim.
- **Dosya başlıkları:** hexyl'den uyarlanan her dosyanın başında kaynak, commit ve lisans satırı olacak.
- **Telif satırı (22 Aralık 2026'da kararlaştırıldı):** "Copyright (c) 2026 hexyl-rattle-test contributors". Genel ad, kimseyi hexyl'in sahibi gibi göstermiyor ve yalnızca bu depodaki yeni kodu kapsıyor.

## 5. İsim, marka ve bağımsızlık cümlesi

Apache-2.0'ın 6. maddesi açıkça marka hakkı vermiyor; MIT de vermiyor. "Anthropic", "Rattle" ve "hexyl" adlarını yalnızca neyi ölçtüğümüzü anlatmak için kullanacağız.

- README'nin en başında görev tanımındaki cümle aynen duracak: "Bu bağımsız bir deneydir; hexyl veya Anthropic ile bağlantısı yoktur ve onlar tarafından onaylanmamıştır."
- Logo ve görsel kullanılmayacak.
- Bizim derlediğimiz programın adı `hexyl` olmayacak; ölçümlerde `A`, `B`, `C`, `D` adlarını kullanacağız.
- "İlk" yerine "bildiğimiz kadarıyla ilk" diyeceğiz.

## 5a. Yapay zekâ kullanımının açıklanması

Commit'lerde Claude imzası olmayacak, ama README'de ve raporda kodun, sözleşmelerin ve kanıtların Claude Duet ile yazıldığı açıkça belirtilecek. Bunun yasal bir zorunluluk olduğunu düşünmüyorum, ama ölçtüğümüz şey tam olarak bu olduğu için dürüst ve doğru bir seçim. Önceki çalışmaların çoğu da (RattleProof, Rattle issue #369) yapay zekâ ajanı kullandıklarını açıkça yazıyor.

## 5b. Önceki çalışmalardan alıntı

Önceki çalışmalardan hiçbir kod ya da metin kopyalamayacağız; yalnızca sonuçlarını kendi cümlelerimizle anıp bağlantı vereceğiz. Lisansları şöyle: `weklund/rattle-bench` MIT, `johnpyp/rattle-libs` `MIT OR Apache-2.0`, RattleProof Apache-2.0 (GitLab'de), `CS21B043/rattle-bench` Apache-2.0. `iiviie/rattle-vs-rust` deposunda lisans dosyası yok; ondan yalnızca bağlantı vererek alıntı yapacağız. Sonuç tablolarını kopyalamak yerine sayıları kaynağıyla birlikte metin içinde anacağız.

## 6. GitHub Actions kullanımı

GitHub'ın kuralları, Actions'ın deponun yazılım geliştirme işleri için kullanılmasını bekliyor. Rattle derleyicisini kurmak, deponun kendi kodunu derlemek, kanıtlamak ve ölçmek bu tanıma uyuyor. Derleyiciyi başka projelere dağıtan bir hizmete dönüştürmemek yeterli bir önlem.

## 7. Senin kararın gereken noktalar

1. **Telif satırındaki ad:** Kararlaştırıldı: "hexyl-rattle-test contributors".
2. **İkili dosya yayımlama:** Derleyiciyi ve derlenmiş programları yayımlamama önerime katılıyor musun?

Lisans türü ve bağımsızlık cümlesi görev tanımında kararlaştırıldığı için onları artık sormuyorum. Bu notlarda hukuki bir belirsizlik görmüyorum, ama son söz senin; emin olmak istediğin bir durum olursa bir hukukçuya danışmanı öneririm.
