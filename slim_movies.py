import pandas as pd

df = pd.read_csv("datasets/movies_labelled.csv", usecols=[
    "title", "genres", "vote_average", "vote_count", "overview", "poster_path", "mood"
])

# Keep only well-rated movies (same filter your app uses at query time)
df = df[df["vote_count"] >= 100].copy()

# Keep top 500 per mood (more than enough for recommendations)
df = df.sort_values("vote_average", ascending=False)
df = df.groupby("mood").head(500).reset_index(drop=True)

print(df["mood"].value_counts())
print(f"Rows: {len(df)}, Size: {df.memory_usage(deep=True).sum() / 1e6:.1f} MB")

df.to_csv("datasets/movies_labelled_slim.csv", index=False)
print("Saved movies_labelled_slim.csv")