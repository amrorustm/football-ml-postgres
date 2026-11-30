import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

st.set_page_config(page_title="Futbol Maç Sonucu Tahmin Sistemi", layout="wide")
st.title("⚽ Futbol Maç Sonucu Tahmin Sistemi")
st.caption("PostgreSQL & Random Forest İki Yönlü Entegrasyon Paneli")

db_user = os.getenv("DB_USER", "postgres")
db_pass = os.getenv("DB_PASS", "1234")
db_host = os.getenv("DB_HOST", "db")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "football_db")

engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}")

df_all = pd.read_sql("SELECT actual_result, predicted_result FROM match_predictions", engine)
y_true = df_all["actual_result"]
y_pred = df_all["predicted_result"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Accuracy", f"{accuracy_score(y_true, y_pred):.4f}")
c2.metric("Precision", f"{precision_score(y_true, y_pred, average='weighted', zero_division=0):.4f}")
c3.metric("Recall", f"{recall_score(y_true, y_pred, average='weighted', zero_division=0):.4f}")
c4.metric("F1-Score", f"{f1_score(y_true, y_pred, average='weighted', zero_division=0):.4f}")

st.divider()
st.subheader("Veritabanına Kaydedilen Model Tahminleri (Canlı SQL JOIN Çıktısı)")
st.caption("H: Ev Sahibi Kazanır | D: Beraberlik | A: Deplasman Kazanır")

query = """
SELECT p.prediction_id AS "Tahmin ID",
       m.match_date AS "Tarih",
       t1.team_name AS "Ev Sahibi",
       t2.team_name AS "Deplasman",
       m.fthg || ' - ' || m.ftag AS "Skor",
       p.actual_result AS "Gerçek Sonuç",
       p.predicted_result AS "Model Tahmini",
       ROUND(p.win_probability * 100, 1) AS "Güven Oranı (%%)",
       CASE WHEN p.actual_result = p.predicted_result THEN '✅ Doğru' ELSE '❌ Yanlış' END AS "Durum"
FROM match_predictions p
JOIN matches m ON p.match_id = m.match_id
JOIN teams t1 ON m.home_team_id = t1.team_id
JOIN teams t2 ON m.away_team_id = t2.team_id
ORDER BY p.win_probability DESC
LIMIT 100;
"""

df_table = pd.read_sql(query, engine)
st.dataframe(df_table, width="stretch")