import { useState } from 'react'
import MoodResult from '../components/MoodResult'
import { API_BASE } from '../api' 


const GENRE_OPTIONS = [
  'Comedy','Animation','Action','Thriller','Crime','Drama','War','History',
  'Documentary','Western','Romance','Science Fiction','Fantasy','Adventure',
  'Horror','Mystery','Family','Music','TV Movie',
]

const LANG_OPTIONS = ['en','fr','es','de','ja','ko','it','pt','hi','zh']

const PRESETS = [
  {
    name: 'Inception', title: 'Inception',
    overview: 'A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.',
    tagline: 'Your mind is the scene of the crime.',
    genres: ['Action','Science Fiction','Adventure'],
    vote_average: 8.4, vote_count: 34000, popularity: 98.5,
    runtime: 148, budget: 160000000, revenue: 836800000,
    release_year: 2010, original_language: 'en',
  },
  {
    name: 'La La Land', title: 'La La Land',
    overview: 'A jazz musician and an aspiring actress meet and fall in love while pursuing their dreams in Los Angeles.',
    tagline: 'Here\'s to the ones who dream.',
    genres: ['Drama','Romance','Music'],
    vote_average: 7.9, vote_count: 15000, popularity: 45.2,
    runtime: 128, budget: 30000000, revenue: 446092357,
    release_year: 2016, original_language: 'en',
  },
]

const DEFAULTS = {
  title: '', overview: '', tagline: '',
  genres: [], vote_average: 7.0, vote_count: 1000, popularity: 20,
  runtime: 100, budget: 0, revenue: 0, release_year: 2020, original_language: 'en',
}

export default function MovieClassifier() {
  const [form, setForm]     = useState(DEFAULTS)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]   = useState(null)

  const set = (key, val) => setForm(f => ({ ...f, [key]: val }))

  const toggleGenre = (g) => {
    setForm(f => ({
      ...f,
      genres: f.genres.includes(g) ? f.genres.filter(x => x !== g) : [...f.genres, g],
    }))
  }

  const loadPreset = (p) => {
    setForm({ ...p, genres: p.genres })
    setResult(null)
  }

  const submit = async (e) => {
    e.preventDefault()
    setLoading(true); setError(null)
    try {
      const payload = { ...form, genres: form.genres.join(', ') }
      const res = await fetch(`${API_BASE}/predict/movie`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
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
          <span className="text-4xl">🎬</span>
          <h1 className="text-3xl font-bold">Movie Mood Classifier</h1>
        </div>
        <p className="text-gray-400">Enter movie details to predict its emotional mood. Accuracy: 90.4%</p>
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

      <form onSubmit={submit} className="space-y-6">
        {/* Basic info */}
        <div className="card">
          <h2 className="font-semibold text-gray-300 mb-4">Movie Information</h2>
          <div className="space-y-4">
            <div>
              <label className="label">Title *</label>
              <input className="input-field" placeholder="e.g. Inception" value={form.title} onChange={e => set('title', e.target.value)} required />
            </div>
            <div>
              <label className="label">Tagline</label>
              <input className="input-field" placeholder="e.g. Your mind is the scene of the crime." value={form.tagline} onChange={e => set('tagline', e.target.value)} />
            </div>
            <div>
              <label className="label">Overview *</label>
              <textarea className="input-field resize-none" rows={3} placeholder="Brief movie description…" value={form.overview} onChange={e => set('overview', e.target.value)} required />
            </div>
          </div>
        </div>

        {/* Genres */}
        <div className="card">
          <h2 className="font-semibold text-gray-300 mb-4">Genres</h2>
          <div className="flex flex-wrap gap-2">
            {GENRE_OPTIONS.map(g => (
              <button
                key={g} type="button" onClick={() => toggleGenre(g)}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors border ${
                  form.genres.includes(g)
                    ? 'bg-brand-primary border-brand-primary text-white'
                    : 'bg-brand-surface border-brand-border text-gray-400 hover:text-white'
                }`}
              >
                {g}
              </button>
            ))}
          </div>
        </div>

        {/* Metadata */}
        <div className="card">
          <h2 className="font-semibold text-gray-300 mb-4">Metadata</h2>
          <div className="grid md:grid-cols-3 gap-4">
            <div>
              <label className="label">Vote Average</label>
              <input type="number" className="input-field" min={0} max={10} step={0.1} value={form.vote_average} onChange={e => set('vote_average', parseFloat(e.target.value))} />
            </div>
            <div>
              <label className="label">Vote Count</label>
              <input type="number" className="input-field" min={0} value={form.vote_count} onChange={e => set('vote_count', parseInt(e.target.value))} />
            </div>
            <div>
              <label className="label">Popularity</label>
              <input type="number" className="input-field" min={0} step={0.1} value={form.popularity} onChange={e => set('popularity', parseFloat(e.target.value))} />
            </div>
            <div>
              <label className="label">Runtime (min)</label>
              <input type="number" className="input-field" min={0} value={form.runtime} onChange={e => set('runtime', parseInt(e.target.value))} />
            </div>
            <div>
              <label className="label">Release Year</label>
              <input type="number" className="input-field" min={1900} max={2030} value={form.release_year} onChange={e => set('release_year', parseInt(e.target.value))} />
            </div>
            <div>
              <label className="label">Language</label>
              <select className="input-field" value={form.original_language} onChange={e => set('original_language', e.target.value)}>
                {LANG_OPTIONS.map(l => <option key={l} value={l}>{l}</option>)}
                <option value="other">other</option>
              </select>
            </div>
            <div>
              <label className="label">Budget ($)</label>
              <input type="number" className="input-field" min={0} value={form.budget} onChange={e => set('budget', parseInt(e.target.value))} />
            </div>
            <div>
              <label className="label">Revenue ($)</label>
              <input type="number" className="input-field" min={0} value={form.revenue} onChange={e => set('revenue', parseInt(e.target.value))} />
            </div>
          </div>
        </div>

        {error && <p className="text-red-400 text-sm bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3">{error}</p>}

        <button type="submit" disabled={loading} className="btn-primary w-full">
          {loading ? 'Analysing…' : 'Predict Mood'}
        </button>
      </form>

      <MoodResult result={result} subtitle={form.title} />
    </div>
  )
}
