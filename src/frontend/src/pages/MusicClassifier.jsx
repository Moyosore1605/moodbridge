import { useState } from 'react'
import MoodResult from '../components/MoodResult'
import { API_BASE } from '../api' 


const FIELDS = [
  { key: 'valence',          label: 'Valence',          min: 0, max: 1,    step: 0.001, desc: 'Musical positiveness (0=negative, 1=positive)' },
  { key: 'energy',           label: 'Energy',           min: 0, max: 1,    step: 0.001, desc: 'Intensity and activity level' },
  { key: 'danceability',     label: 'Danceability',     min: 0, max: 1,    step: 0.001, desc: 'How suitable for dancing' },
  { key: 'acousticness',     label: 'Acousticness',     min: 0, max: 1,    step: 0.001, desc: 'Confidence the track is acoustic' },
  { key: 'instrumentalness', label: 'Instrumentalness', min: 0, max: 1,    step: 0.001, desc: 'Predicts whether track has no vocals' },
  { key: 'liveness',         label: 'Liveness',         min: 0, max: 1,    step: 0.001, desc: 'Presence of audience in recording' },
  { key: 'loudness',         label: 'Loudness (dB)',    min: -60, max: 0,  step: 0.1,   desc: 'Overall loudness in decibels' },
  { key: 'speechiness',      label: 'Speechiness',      min: 0, max: 1,    step: 0.001, desc: 'Presence of spoken words' },
  { key: 'tempo',            label: 'Tempo (BPM)',      min: 40, max: 250, step: 0.1,   desc: 'Estimated beats per minute' },
]

const DEFAULTS = {
  track_name: '', artist_name: '',
  valence: 0.5, energy: 0.5, danceability: 0.5, acousticness: 0.2,
  instrumentalness: 0.0, liveness: 0.1, loudness: -8, speechiness: 0.05, tempo: 120,
}

const PRESETS = [
  { name: 'Blinding Lights', artist: 'The Weeknd', values: { valence: 0.334, energy: 0.730, danceability: 0.514, acousticness: 0.00146, instrumentalness: 0.0, liveness: 0.0983, loudness: -5.934, speechiness: 0.0539, tempo: 171.0 } },
  { name: 'Weightless', artist: 'Marconi Union', values: { valence: 0.188, energy: 0.139, danceability: 0.387, acousticness: 0.857, instrumentalness: 0.921, liveness: 0.0832, loudness: -17.0, speechiness: 0.0367, tempo: 66.0 } },
  { name: 'HUMBLE.', artist: 'Kendrick Lamar', values: { valence: 0.421, energy: 0.621, danceability: 0.904, acousticness: 0.000282, instrumentalness: 0.0, liveness: 0.0875, loudness: -6.376, speechiness: 0.189, tempo: 150.0 } },
]

export default function MusicClassifier() {
  const [form, setForm]     = useState(DEFAULTS)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]   = useState(null)

  const set = (key, val) => setForm(f => ({ ...f, [key]: val }))

  const loadPreset = (p) => {
    setForm(f => ({ ...f, track_name: p.name, artist_name: p.artist, ...p.values }))
    setResult(null)
  }

  const submit = async (e) => {
    e.preventDefault()
    setLoading(true); setError(null)
    try {
      const res = await fetch(`${API_BASE}/predict/music`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      if (!res.ok) throw new Error((await res.json()).detail || 'Request failed')
      setResult(await res.json())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto px-6 py-12">
      {/* Header */}
      <div className="mb-10">
        <div className="flex items-center gap-3 mb-3">
          <span className="text-4xl">🎵</span>
          <h1 className="text-3xl font-bold">Music Mood Classifier</h1>
        </div>
        <p className="text-gray-400">Enter Spotify audio features to predict a track's emotional mood.</p>
      </div>

      {/* Presets */}
      <div className="mb-8">
        <p className="label mb-2">Quick Presets</p>
        <div className="flex flex-wrap gap-2">
          {PRESETS.map(p => (
            <button key={p.name} onClick={() => loadPreset(p)} className="btn-secondary text-sm py-2">
              {p.name}
            </button>
          ))}
        </div>
      </div>

      <form onSubmit={submit}>
        {/* Track info */}
        <div className="card mb-6">
          <h2 className="font-semibold text-gray-300 mb-4">Track Information</h2>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <label className="label">Track Name</label>
              <input className="input-field" placeholder="e.g. Blinding Lights" value={form.track_name} onChange={e => set('track_name', e.target.value)} />
            </div>
            <div>
              <label className="label">Artist Name</label>
              <input className="input-field" placeholder="e.g. The Weeknd" value={form.artist_name} onChange={e => set('artist_name', e.target.value)} />
            </div>
          </div>
        </div>

        {/* Audio features */}
        <div className="card mb-6">
          <h2 className="font-semibold text-gray-300 mb-5">Audio Features</h2>
          <div className="grid md:grid-cols-2 gap-6">
            {FIELDS.map(f => (
              <div key={f.key}>
                <div className="flex justify-between mb-1">
                  <label className="label mb-0">{f.label}</label>
                  <span className="text-brand-accent text-sm font-mono font-semibold">
                    {Number(form[f.key]).toFixed(f.key === 'tempo' ? 1 : f.key === 'loudness' ? 1 : 3)}
                  </span>
                </div>
                <input
                  type="range"
                  min={f.min} max={f.max} step={f.step}
                  value={form[f.key]}
                  onChange={e => set(f.key, parseFloat(e.target.value))}
                  className="w-full h-2 bg-brand-surface rounded-full appearance-none cursor-pointer accent-brand-primary"
                />
                <p className="text-gray-600 text-xs mt-1">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>

        {error && <p className="text-red-400 text-sm mb-4 bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3">{error}</p>}

        <button type="submit" disabled={loading} className="btn-primary w-full text-center">
          {loading ? 'Analysing…' : 'Predict Mood'}
        </button>
      </form>

      <MoodResult result={result} subtitle={form.track_name ? `${form.track_name} · ${form.artist_name}` : 'Track'} />
    </div>
  )
}
