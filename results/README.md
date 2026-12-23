# Ham çıktılar

`docs/` altındaki belgelerde geçen her sayı buradaki bir dosyadan geliyor. Dosya adındaki numara, GitHub Actions çalıştırmasının numarası.

| Klasör | Ne var | Hangi belge kullanıyor |
|---|---|---|
| `compare/` | hexyl ile Rattle sürümünün sabit takım ve rastgele karşılaştırması (`compare.yml`) | comparison.md |
| `proofs/` | Bütün kanıtlarla, önbelleksiz derleme (`prove.yml`) | comparison.md, proofs.md |
| `measurements/` | Derleme süreleri, tek satırlık düzenlemeler, hız, boyut ve bellek (`measurements.yml`) | comparison.md |
| `experiments/` | Her hata ve düzenleme için bir günlük, hepsinin özeti `summary.json` (`experiments.yml`) | experiments.md, findings.md |
| `compiler/` | Rattle derleyicisinin kaynaktan derlenmesi (`build-rattle.yml`) | building-rattle.md |
| `proof-cost.csv` | Her teoremin kredi ve derleme sayısı | proofs.md |
| `line-counts.txt` | `bench/count_lines.py` çıktısı | comparison.md, proofs.md |
