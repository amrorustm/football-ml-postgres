# ⚽ Futbol Maç Sonucu Tahmin Sistemi (PostgreSQL & Random Forest)

İngiltere Premier Ligi geçmiş karşılaşma verileri (`matches.csv`) kullanılarak maç sonuçlarını (**Ev Sahibi Galibiyeti**, **Beraberlik**, **Deplasman Galibiyeti**) sınıflandıran, PostgreSQL ile iki yönlü tam entegre çalışan uçtan uca makine öğrenmesi projesidir.

**Hazırlayan:** Amro Rustm (240404968)

---

## 🏗️ Sistem Mimarisi

![Sistem Mimarisi](4_sistem_mimarisi.png)

---

## 📊 Model Performans Metrikleri

7.250 karşılaşma kaydı (%80 eğitim, %20 test) üzerinde eğitilen `RandomForestClassifier` modelinin test sonuçları:

| Metrik | Skor |
| :--- | :---: |
| **Accuracy (Doğruluk)** | **0.5979 (%59,79)** |
| **Precision (Kesinlik)** | **0.5595** |
| **Recall (Duyarlılık)** | **0.5979** |
| **F1-Score** | **0.5565** |

---

## 🚀 Kurulum ve Çalıştırma

1. **Veritabanı Şemasını Oluşturun:**
   PostgreSQL üzerinde `football_db` veritabanını açın ve `schema.sql` dosyasını çalıştırın.
2. **Gerekli Kütüphaneleri Kurun:**
   ```bash
   pip install pandas sqlalchemy psycopg2-binary scikit-learn streamlit
