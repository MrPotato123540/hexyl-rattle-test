# Kararlar

Bu dosya, kapsamı, sözleşmeleri ve projenin kurallarını değiştiren kararları gerekçeleriyle kaydeder.

## 2026-12-22: Lisans ve telif satırı

Depo, hexyl'in kendi lisans seçeneği olan `MIT OR Apache-2.0` ile lisanslandı. Bu karar görev tanımının ikinci sürümünde verildi. `LICENSE-MIT` dosyasındaki telif satırı "Copyright (c) 2026 hexyl-rattle-test contributors" olarak yazıldı. Proje sahibi önce kendi GitHub kullanıcı adını düşündü, ama başkasına ait bir projenin sahibi gibi görünmek istemediği için genel adı seçti. Bu satır yalnızca bu depoda yeni yazılan kodu kapsar; hexyl'in lisans metinleri `THIRD_PARTY_LICENSES.md` dosyasında olduğu gibi duruyor.

## 2026-12-22: Rattle derleyicisini edinme yolu

Rattle derleyicisi, bu deponun GitHub Actions iş akışıyla `anthropics/rattle` commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`'dan kaynaktan derlenecek (görev tanımındaki Yol 1). Gerekçe: kimsenin imzasız derlenmiş dosyasına güvenmek gerekmiyor. Çıkan dosyanın SHA-256 değeri, topluluğun yayımladığı değerle yalnızca karşılaştırılıyor; o dosya indirilmiyor.

## 2026-12-22: Rattle işleri Actions üzerinde çalışacak

Aşama 0'da kullanılan bulut makinesinin ağ ayarları Bazel'in sunucularına izin vermediği için Rattle'ın kanıtlı derlemeleri ve ölçümleri bu deponun Actions makinelerinde yapılacak. Ayrıntılar `docs/asama0/ORTAM.md` dosyasında.
