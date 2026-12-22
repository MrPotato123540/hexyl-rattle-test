# hexyl-rattle-test

Bu bağımsız bir deneydir; hexyl veya Anthropic ile bağlantısı yoktur ve onlar tarafından onaylanmamıştır.

Bu depo, popüler hex görüntüleyici [hexyl](https://github.com/sharkdp/hexyl)'in seçilmiş bir bölümünü Anthropic'in araştırma ön izlemesi olan [Rattle](https://github.com/anthropics/rattle) diliyle yeniden yazıp kanıtlı hâle getirmenin bedelini ölçmek için açıldı. Cevaplamaya çalıştığımız soru şu: popüler ve gerçek bir aracı kanıtlı hâle getirmek kaç dolar tutuyor ve karşılığında ne alınıyor?

## hexyl'e teşekkür

Bu projenin her şeyi hexyl'e dayanıyor. Doğruluk ölçütümüz, Rattle sürümünün çıktısının hexyl `v0.17.0`'ın çıktısıyla bayt bayt aynı olması; karşılaştırmalarda referans olarak da hiçbir değişiklik yapılmamış orijinal hexyl kullanılıyor. hexyl'i yazan David Peter'a ve hexyl'e katkıda bulunan herkese, bu kadar özenli ve iyi belgelenmiş bir aracı açık kaynak olarak paylaştıkları için teşekkür ederiz. Rattle sürümü hexyl'in koduna bakılarak yazılacağı için hexyl'in lisans metinleri `THIRD_PARTY_LICENSES.md` dosyasında tutulacak.

## Yapay zekâ kullanımı

Bu depodaki kod, sözleşmeler ve kanıtlar Claude Duet ile yazılıyor. Bunun maliyetini ölçmek projenin konusunun bir parçası.

## Durum

Aşama 0 (ortam ve fizibilite) tamamlandı. Şu anda Rattle derleyicisinin GitHub Actions üzerinde kaynaktan derlenmesi hazırlanıyor.

## Lisans

Bu depodaki yeni kod, hexyl gibi `MIT OR Apache-2.0` ile lisanslıdır: [LICENSE-MIT](LICENSE-MIT) ve [LICENSE-APACHE](LICENSE-APACHE). Telif satırı "hexyl-rattle-test contributors" diye genel bırakıldı ve yalnızca bu depoda yeni yazılan kodu kapsar. hexyl'in ve bu depoda kullanılan diğer projelerin lisans metinleri `THIRD_PARTY_LICENSES.md` dosyasında ayrıca tutulur.
