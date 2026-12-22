# Devam edelim mi? — Aşama 0 özeti (görev tanımının ikinci sürümüne göre)

**Kısa cevap:** Evet, proje yapılabilir ve dört parçalı farkımız bildiğimiz kadarıyla hâlâ başka bir yerde yok. Yalnız sözleşmeyi sınayan deney artık tek başına yeni sayılmaz. Rattle'ı da bu bulut makinesinde değil, senin deponda GitHub Actions üzerinde çalıştırmamız gerekiyor.

## Ne bitti?

Sabit sürümleri kaydettim: hexyl `v0.17.0` etiketi `8eb6d4771ce1ec7af65d06bd335457783b77d557` commit'ine, Rattle `3237c1496` ise `3237c1496bb7566637d2bacf51c67d8c984d4e56` commit'ine karşılık geliyor. Rattle'ın şu anki `main` dalı da tam bu commit. Rust için makinede kurulu olan 1.97.0'ı seçtim. İstenen belgeleri okudum; 1279 satırlık AnTT kılavuzunun yalnızca başlıklarını taradım. Görev tanımındaki beş önceki çalışmayı tek tek açıp özetlerini doğruladım ve lisans notlarını yeni kurallara göre güncelledim.

## Önceki çalışmalar: ne doğru, ne eksik?

RattleProof, weklund ve iiviie özetlerin doğru. iiviie özetinde bir eksik var: onlar da iki küçük fonksiyona üç hata ekleyip üçünün de reddedildiğini göstermişler. johnpyp özeti kısmen doğru: ana README'de kıyas sonucu yok, ama örneklerin klasörlerinde asıllarıyla karşılaştırma betikleri var ve iki taşıma da kanıtsız derleniyor. Rattle issue #369 doğru: üç kod hatasından ikisi, sözleşmeler ilgili alanları kısıtlamadığı için kanıtlı derlemeden geçmiş.

## Farkımız

Teorem başına dolar maliyetini hiçbir çalışma vermiyor; bu en güçlü farkımız. Popüler bir aracın kanıtlı ve bayt bayt aynı bir sürümüne de rastlamadım. Ekran çıktısı için "hiçbir bayt kaybolmaz" kanıtı da bulunmuyor. Sözleşmeyi sınayan deneyin ise artık öncülleri var (#369, weklund'un yanıltıcı sözleşme denemesi, RattleProof'un spesifikasyon saldırı turu). Bu yüzden 9.3'ü yeni bir fikir olarak değil, bu gözlemlerin sistemli bir ölçümü olarak sunmayı ve #369'u çıkış noktası olarak anmayı öneriyorum.

## Engeller (değişmedi)

Bu oturumun ağ ayarları Bazel'in sunucularına izin vermiyor, oysa Rattle'ın kanıtlı derlemesi Bazel'e bağlı. Makinede 15,71 GiB bellek var ve takas alanı yok; makine boşta kalınca da geri alınıyor. Deponu okuyabiliyorum ama yazamıyorum, çünkü Claude GitHub uygulaması depoya kurulu değil.

## Senden beklediğim kararlar

1. **Yol 1'e onay:** Depona bir Actions iş akışı ekleyip Rattle'ı kaynaktan derlememe izin veriyor musun? Örnek depolara göre bu yaklaşık dört saat sürüyor.
2. **Depoya yazma izni:** Claude GitHub uygulamasını yalnızca `hexyl-rattle-test` deposuna kurabilir misin? Kurmazsan dosyaları ben hazırlarım, sen yüklersin, ama Actions günlüklerini okuyamam.
3. **Telif satırındaki ad:** GitHub kullanıcı adın mı, yoksa genel bir ad mı yazılsın?
4. **Harcama:** Ayarlar > Kullanım sayfasındaki güncel değeri yazarsan `MALIYET.csv` dosyasına ekleyeceğim.

Bu kararlar gelmeden hiçbir şeyi depona göndermeyeceğim, Actions'ı açmayacağım ve üçüncü kişinin derlediği dosyayı indirmeyeceğim.
