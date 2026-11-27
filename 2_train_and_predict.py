import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# PostgreSQL Bağlantısı
DB_URI = "postgresql+psycopg2://postgres:1234@localhost:5432/football_db"
engine = create_engine(DB_URI)

# 1. VERİYİ DOĞRUDAN VERİTABANINDAN ÇEKME (SQL JOIN Sorgusu)
query = """
SELECT m.match_id, m.home_team_id, m.away_team_id,
       m.hs, m.as_shots, m.hst, m.ast, m.hc, m.ac, m.hy, m.ay, m.hr, m.ar, m.ftr
FROM matches m;
"""
df = pd.read_sql(query, engine)
print(f"Veritabanından {len(df)} maç kaydı çekildi.")

# 2. VERİ ÖN İŞLEME (Preprocessing)
match_ids = df["match_id"]
X = df.drop(columns=["match_id", "ftr"])
y = df["ftr"] # H: Ev Sahibi, D: Beraberlik, A: Deplasman

# Eğitim ve Test ayrımı (%80 Eğitim, %20 Test)
X_train, X_test, y_train, y_test, id_train, id_test = train_test_split(
    X, y, match_ids, test_size=0.2, random_state=42, stratify=y
)

# Sayısal değerleri ölçeklendirme (StandardScaler)
scaler = StandardScaler()
num_cols = ["hs", "as_shots", "hst", "ast", "hc", "ac", "hy", "ay", "hr", "ar"]
X_train[num_cols] = scaler.fit_transform(X_train[num_cols])
X_test[num_cols] = scaler.transform(X_test[num_cols])

# 3. MODEL EĞİTİMİ (Random Forest Sınıflandırıcı)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 4. TAHMİN VE PERFORMANS METRİKLERİ
y_pred = model.predict(X_test)
y_prob = model.predict_proba(X_test).max(axis=1)

print("\n--- MODEL PERFORMANS METRİKLERİ ---")
print(f"Accuracy  : {accuracy_score(y_test, y_pred):.4f}")
print(f"Precision : {precision_score(y_test, y_pred, average='weighted'):.4f}")
print(f"Recall    : {recall_score(y_test, y_pred, average='weighted'):.4f}")
print(f"F1-Score  : {f1_score(y_test, y_pred, average='weighted'):.4f}")

# 5. SONUÇLARI TEKRAR VERİTABANINA KAYDETME (İki Yönlü Akış)
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE match_predictions RESTART IDENTITY;"))

results_df = pd.DataFrame({
    "match_id": id_test.values,
    "actual_result": y_test.values,
    "predicted_result": y_pred,
    "win_probability": y_prob.round(4),
    "model_name": "RandomForestClassifier"
})

results_df.to_sql("match_predictions", engine, if_exists="append", index=False)
print(f"\nBaşarılı: {len(results_df)} tahmin sonucu PostgreSQL 'match_predictions' tablosuna kaydedildi!")