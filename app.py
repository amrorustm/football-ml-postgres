from flask import Flask, jsonify, request
from flasgger import Swagger
from sqlalchemy import create_engine, text
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import os

app = Flask(__name__)
swagger = Swagger(app)

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "1234")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "football_db")

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

def train_model():
    query = "SELECT home_team_id, away_team_id, ftr FROM matches"
    df = pd.read_sql(query, engine)
    X = df[["home_team_id", "away_team_id"]]
    y = df["ftr"]
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X, y)
    return clf

model = train_model()

@app.route("/", methods=["GET"])
def home():
    """
    API Saglik Kontrolu
    ---
    responses:
      200:
        description: API calisiyor
    """
    return jsonify({
        "status": "aktif",
        "proje": "Futbol Mac Sonucu Tahmin Sistemi",
        "swagger_ui": "/apidocs"
    })

@app.route("/predictions", methods=["GET"])
def get_predictions():
    """
    Veritabanindaki Son Tahminleri Listele
    ---
    parameters:
      - name: limit
        in: query
        type: integer
        required: false
        default: 10
        description: Getirilecek kayit sayisi
    responses:
      200:
        description: Tahmin listesi basariyla getirildi
    """
    limit = request.args.get("limit", default=10, type=int)
    query = text("""
        SELECT p.prediction_id, t1.team_name AS home_team, t2.team_name AS away_team,
               p.actual_result, p.predicted_result, p.win_probability
        FROM match_predictions p
        JOIN matches m ON p.match_id = m.match_id
        JOIN teams t1 ON m.home_team_id = t1.team_id
        JOIN teams t2 ON m.away_team_id = t2.team_id
        ORDER BY p.prediction_id ASC
        LIMIT :limit
    """)
    with engine.connect() as conn:
        rows = conn.execute(query, {"limit": limit}).mappings().all()
    return jsonify([dict(r) for r in rows])

@app.route("/predict", methods=["POST"])
def predict_match():
    """
    Yeni Bir Mac Icin Canli Sonuc Tahmini Yap
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - home_team_id
            - away_team_id
          properties:
            home_team_id:
              type: integer
              example: 1
            away_team_id:
              type: integer
              example: 2
    responses:
      200:
        description: Tahmin sonucu uretildi
    """
    data = request.get_json()
    home_id = data.get("home_team_id")
    away_id = data.get("away_team_id")

    X_new = pd.DataFrame([[home_id, away_id]], columns=["home_team_id", "away_team_id"])
    pred = model.predict(X_new)[0]
    proba = float(max(model.predict_proba(X_new)[0]))

    sonuc_aciklama = {"H": "Ev Sahibi Galibiyeti", "D": "Beraberlik", "A": "Deplasman Galibiyeti"}
    return jsonify({
        "home_team_id": home_id,
        "away_team_id": away_id,
        "predicted_result": pred,
        "aciklama": sonuc_aciklama.get(pred, pred),
        "win_probability": round(proba, 4)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
