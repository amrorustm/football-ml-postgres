import pandas as pd
from sqlalchemy import create_engine, text

DB_URI = "postgresql+psycopg2://postgres:1234@db:5432/football_db"
engine = create_engine(DB_URI)

# 1. أ–nceki yarؤ±m kalan kayؤ±tlarؤ± temizle
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE match_predictions, matches, teams RESTART IDENTITY CASCADE;"))

# 2. CSV Dosyasؤ±nؤ± Oku ve Eksik Satؤ±rlarؤ± Temizle
df = pd.read_csv("matches.csv")
df = df.dropna(subset=["HomeTeam", "AwayTeam", "FTR", "HS", "AS", "HST", "AST"]).reset_index(drop=True)

# 3. Benzersiz Takؤ±mlarؤ± 'teams' Tablosuna Aktar
all_teams = sorted(list(set(df["HomeTeam"]).union(set(df["AwayTeam"]))))
teams_df = pd.DataFrame({"team_name": all_teams})
teams_df.to_sql("teams", engine, if_exists="append", index=False)
print(f"Baإںarؤ±lؤ±: {len(teams_df)} takؤ±m 'teams' tablosuna eklendi.")

# 4. Takؤ±m ID'lerini Eإںleإںtir ve Benzersiz Satؤ±r ID'si ile Maأ§larؤ± Aktar
teams_db = pd.read_sql("SELECT team_id, team_name FROM teams;", engine)
team_map = dict(zip(teams_db["team_name"], teams_db["team_id"]))

matches_df = pd.DataFrame({
    "match_id": df.index + 1,
    "match_date": df["Date"],
    "home_team_id": df["HomeTeam"].map(team_map),
    "away_team_id": df["AwayTeam"].map(team_map),
    "fthg": df["FTHG"].astype(int),
    "ftag": df["FTAG"].astype(int),
    "ftr": df["FTR"],
    "hs": df["HS"].astype(int),
    "as_shots": df["AS"].astype(int),
    "hst": df["HST"].astype(int),
    "ast": df["AST"].astype(int),
    "hc": df["HC"].fillna(0).astype(int),
    "ac": df["AC"].fillna(0).astype(int),
    "hy": df["HY"].fillna(0).astype(int),
    "ay": df["AY"].fillna(0).astype(int),
    "hr": df["HR"].fillna(0).astype(int),
    "ar": df["AR"].fillna(0).astype(int)
})

matches_df.to_sql("matches", engine, if_exists="append", index=False)
print(f"Baإںarؤ±lؤ±: {len(matches_df)} maأ§ 'matches' tablosuna eklendi.")
