# import pandas as pd
# import requests
# import base64
# import time
# import os

# CLIENT_ID     = os.getenv('SPOTIFY_CLIENT_ID')     or input('Client ID: ')
# CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET') or input('Client Secret: ')

# # ── Get access token ───────────────────────────────────────────────────────
# def get_token():
#     creds = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
#     res = requests.post(
#         'https://accounts.spotify.com/api/token',
#         headers={'Authorization': f'Basic {creds}'},
#         data={'grant_type': 'client_credentials'}
#     )
#     return res.json()['access_token']

# token = get_token()
# headers = {'Authorization': f'Bearer {token}'}

# # ── Load dataset ───────────────────────────────────────────────────────────
# df = pd.read_csv('datasets/278k_labelled_uri.csv')

# LABEL_MAP = {0: 'Happy', 1: 'Energetic', 2: 'Sad', 3: 'Calm'}
# df['mood'] = df['labels'].map(LABEL_MAP)

# # Sample 50 per mood = 200 tracks total
# sample = df.groupby('mood', group_keys=False).apply(
#     lambda x: x.sample(min(50, len(x)), random_state=42)
# ).reset_index(drop=True)

# print(f"Fetching names for {len(sample)} tracks...")

# # ── Fetch track info in batches of 50 ─────────────────────────────────────
# track_ids = sample['uri'].str.split(':').str[-1].tolist()
# results   = []

# for i in range(0, len(track_ids), 50):
#     batch = track_ids[i:i+50]
#     res   = requests.get(
#         'https://api.spotify.com/v1/tracks',
#         headers=headers,
#         params={'ids': ','.join(batch)}
#     )
#     if res.status_code == 401:   # token expired
#         token   = get_token()
#         headers = {'Authorization': f'Bearer {token}'}
#         res     = requests.get('https://api.spotify.com/v1/tracks',
#                                headers=headers, params={'ids': ','.join(batch)})
    
#     for t in res.json().get('tracks', []):
#         if t:
#             results.append({
#                 'track_id':   t['id'],
#                 'track_name': t['name'],
#                 'artist':     t['artists'][0]['name'],
#                 'spotify_url': t['external_urls']['spotify'],
#                 'preview_url': t.get('preview_url', ''),
#                 'album_art':   t['album']['images'][1]['url'] if t['album']['images'] else '',
#             })
    
#     time.sleep(0.1)
#     print(f"  {min(i+50, len(track_ids))}/{len(track_ids)} done")

# # ── Merge mood labels back ─────────────────────────────────────────────────
# fetched = pd.DataFrame(results)
# sample = sample.copy()
# sample['track_id'] = sample['uri'].str.split(':').str[-1]
# out = sample.merge(fetched, on='track_id', how='inner')
# out = out[['track_name', 'artist', 'mood', 'spotify_url', 'preview_url', 'album_art']]

# out.to_csv('datasets/music_labelled.csv', index=False)
# print(f"\nSaved {len(out)} tracks to datasets/music_labelled.csv")
# print(out['mood'].value_counts())


import pandas as pd
import requests
import base64
import time
import os

CLIENT_ID     = os.getenv('SPOTIFY_CLIENT_ID')     or input('Client ID: ')
CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET') or input('Client Secret: ')

def get_token():
    creds = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    res = requests.post(
        'https://accounts.spotify.com/api/token',
        headers={'Authorization': f'Basic {creds}'},
        data={'grant_type': 'client_credentials'}
    )
    return res.json()['access_token']

token = get_token()
headers = {'Authorization': f'Bearer {token}'}

df = pd.read_csv('datasets/278k_labelled_uri.csv')
LABEL_MAP = {0: 'Happy', 1: 'Energetic', 2: 'Sad', 3: 'Calm'}
df['mood'] = df['labels'].map(LABEL_MAP)

sample = df.groupby('mood', group_keys=False).apply(
    lambda x: x.sample(min(50, len(x)), random_state=42), include_groups=False
).reset_index(drop=True)

# Re-attach mood after include_groups drops it
sample['mood'] = df.loc[sample.index, 'mood'].values
sample['track_id'] = sample['uri'].str.split(':').str[-1]

track_ids = sample['track_id'].tolist()
print(f"Fetching names for {len(track_ids)} tracks...")

# Build a dict: track_id -> track info
track_info = {}
for i in range(0, len(track_ids), 50):
    batch = track_ids[i:i+50]
    res = requests.get(
        'https://api.spotify.com/v1/tracks',
        headers=headers,
        params={'ids': ','.join(batch)}
    )
    if res.status_code == 401:
        token = get_token()
        headers = {'Authorization': f'Bearer {token}'}
        res = requests.get('https://api.spotify.com/v1/tracks',
                          headers=headers, params={'ids': ','.join(batch)})
    for t in res.json().get('tracks', []):
        print(f"Batch {i//50 + 1}: got {len(raw_tracks)} tracks, non-null: {sum(1 for t in raw_tracks if t)}")
        if t:
            track_info[t['id']] = {
                'track_name':  t['name'],
                'artist':      t['artists'][0]['name'],
                'spotify_url': t['external_urls']['spotify'],
                'preview_url': t.get('preview_url') or '',
                'album_art':   t['album']['images'][1]['url'] if len(t['album']['images']) > 1 else '',
            }
    time.sleep(0.1)
    print(f"  {min(i+50, len(track_ids))}/{len(track_ids)} done")
    print(f"track_info has {len(track_info)} entries")
    print("Sample track_ids from dataset:", track_ids[:3])
    print("Sample keys from track_info:", list(track_info.keys())[:3])

# Build output from sample rows
rows = []
for _, row in sample.iterrows():
    tid = row['track_id']
    if tid in track_info:
        rows.append({**track_info[tid], 'mood': row['mood']})

out = pd.DataFrame(rows)
out.to_csv('datasets/music_labelled.csv', index=False)
print(f"\nSaved {len(out)} tracks to datasets/music_labelled.csv")
print(out['mood'].value_counts())