import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text

DB_URI = "postgresql+psycopg2://postgres:1234@localhost:5432/football_db"
engine = create_engine(DB_URI)

st.set_page_config(page_title="Futbol Maç Tahmin Sistemi", layout="wide")
st.title("⚽ Futbol Maç Sonucu Tahmin Sistemi")
st.markdown("**PostgreSQL & Random Forest İki Yönlü Entegrasyon Paneli**")

# Üst Bilgi Kartları
col1, col2, col3, col4 = st.columns(4)
col1.metric("Accuracy", "0.5979")
col2.metric("Precision", "0.5595")
col3.metric("Recall", "0.5979")
col4.metric("F1-Score", "0.5565")

st.divider()

# Veritabanındaki 3 Tabloyu JOIN ile Birleştirip Çekme
query = text("""
SELECT 
    p.prediction_id AS "Tahmin ID",
    m.match_date AS "Tarih",
    t1.team_name AS "Ev Sahibi",
    t2.team_name AS "Deplasman",
    m.fthg || ' - ' || m.ftag AS "Skor",
    p.actual_result AS "Gerçek Sonuç",
    p.predicted_result AS "Model Tahmini",
    ROUND(p.win_probability * 100, 1) AS "Güven Oranı",
    CASE WHEN p.actual_result = p.predicted_result THEN '✅ Doğru' ELSE '❌ Yanlış' END AS "Durum"
FROM match_predictions p
JOIN matches m ON p.match_id = m.match_id
JOIN teams t1 ON m.home_team_id = t1.team_id
JOIN teams t2 ON m.away_team_id = t2.team_id
ORDER BY p.win_probability DESC
LIMIT 100;
""")

with engine.connect() as conn:
    df_results = pd.read_sql(query, conn)

st.subheader("Veritabanına Kaydedilen Model Tahminleri (Canlı SQL JOIN Çıktısı)")
st.caption("H: Ev Sahibi Kazanır | D: Beraberlik | A: Deplasman Kazanır")
st.dataframe(df_results, use_container_width=True)