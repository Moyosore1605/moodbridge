import pandas as pd
import joblib
import json
import numpy as np
from scipy.sparse import csr_matrix, hstack

# Load model artefacts
model  = joblib.load('models/movie_best_model.joblib')
scaler = joblib.load('models/movie_scaler.joblib')
tfidf  = joblib.load('models/movie_tfidf.joblib')
meta   = json.load(open('models/movie_model_meta.json'))

label_map      = {int(k): v for k, v in meta['label_map'].items()}
numeric_feats  = meta['numeric_features']
all_genres     = meta['all_genre_names']
top_langs      = meta['top_languages']

df = pd.read_csv('datasets/TMDB_movie_dataset_v11.csv')

# Filter usable rows
df = df[df['status'] == 'Released'].copy()
df = df[df['vote_count'] >= 10].copy()
df = df.dropna(subset=['overview']).copy()
df = df.reset_index(drop=True)
print(f"Rows to label: {len(df)}")

def build_row(row):
    lang = row['original_language'] if row['original_language'] in top_langs else 'other'
    lang_cols = {f'lang_{l}': 0 for l in top_langs + ['other']}
    lang_cols[f'lang_{lang}'] = 1

    film_genres = [g.strip() for g in str(row.get('genres', '')).split(',') if g.strip()]
    genre_cols = {f'genre_{g.replace(" ", "_")}': int(g in film_genres) for g in all_genres}

    try: year = int(str(row.get('release_date', '2000'))[:4])
    except: year = 2000

    num = {
        'vote_average': row.get('vote_average', 0),
        'vote_count':   row.get('vote_count', 0),
        'popularity':   row.get('popularity', 0),
        'runtime':      row.get('runtime', 0) or 0,
        'budget':       row.get('budget', 0) or 0,
        'revenue':      row.get('revenue', 0) or 0,
        'release_year': year,
        **lang_cols, **genre_cols,
    }
    return num

rows = []
for _, row in df.iterrows():
    rows.append(build_row(row))

X_num = pd.DataFrame(rows)
for col in numeric_feats:
    if col not in X_num.columns:
        X_num[col] = 0
X_num = X_num[numeric_feats].fillna(0).astype(np.float32)

tagline  = df['tagline'].fillna('')
overview = df['overview'].fillna('')
texts    = (tagline + ' ' + tagline + ' ' + overview).tolist()
X_text   = tfidf.transform(texts)

X_combined = hstack([csr_matrix(X_num.values), X_text])
X_scaled   = scaler.transform(X_combined)

preds = model.predict(X_scaled)
df['mood'] = [label_map[int(p)] for p in preds]

# Save only columns we need
out = df[['id','title','genres','vote_average','vote_count','popularity',
          'overview','poster_path','release_date','mood']].copy()
out.to_csv('datasets/movies_labelled.csv', index=False)
print("Done! Mood distribution:")
print(df['mood'].value_counts())