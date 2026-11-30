# ⚽ Futbol Maç Sonucu Tahmin Sistemi
**PostgreSQL ve Random Forest Algoritması ile İki Yönlü Veritabanı Entegrasyonu, REST API ve Docker Mimarisi**

İngiltere Premier Ligi geçmiş karşılaşma verilerini (`matches.csv`) kullanarak maç sonuçlarını (**H**: Ev Sahibi Galibiyeti, **D**: Beraberlik, **A**: Deplasman Galibiyeti) sınıflandıran uçtan uca bir makine öğrenmesi, ilişkisel veritabanı, REST API ve Docker Compose projesidir.

---

## 📊 Model Performans Metrikleri

7.250 karşılaşma kaydı (%80 eğitim, %20 test) üzerinde eğitilen `RandomForestClassifier` modelinin test sonuçları:

| Metrik | Skor |
| :--- | :--- |
| **Accuracy (Doğruluk)** | **0.5979 (%59,79)** |
| **Precision (Kesinlik)** | **0.5595** |
| **Recall (Duyarlılık)** | **0.5979** |
| **F1-Score** | **0.5565** |

---

## 🐳 Docker Compose ile Tek Komutta Kurulum ve Çalıştırma (Önerilen)

Tüm servisleri (**PostgreSQL 16**, **Flask REST API + Swagger UI** ve **Streamlit**) tek komutla ayağa kaldırmak için proje klasöründe şu komutu çalıştırın:

```bash
docker compose up --build
