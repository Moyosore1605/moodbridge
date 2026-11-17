import { useState } from 'react'
import { API_BASE } from '../api' 

const MOODS = ['Happy', 'Energetic', 'Sad', 'Calm']
const DOMAINS = ['music', 'movie']

const MOOD_CONFIG = {
  Happy:     { emoji: '😊', color: 'text-mood-happy',     bg: 'bg-mood-happy/10',     border: 'border-mood-happy/30'     },
  Energetic: { emoji: '⚡', color: 'text-mood-energetic', bg: 'bg-mood-energetic/10', border: 'border-mood-energetic/30' },
  Sad:       { emoji: '🌧', color: 'text-mood-sad',       bg: 'bg-mood-sad/10',       border: 'border-mood-sad/30'       },
  Calm:      { emoji: '🍃', color: 'text-mood-calm',      bg: 'bg-mood-calm/10',      border: 'border-mood-calm/30'      },
}

const EXAMPLES = [
  { mood: 'Energetic', domain: 'music',  label: 'Energetic music → movies' },
  { mood: 'Calm',      domain: 'movie',  label: 'Calm movies → music' },
  { mood: 'Sad',       domain: 'music',  label: 'Sad music → movies' },
  { mood: 'Happy',     domain: 'movie',  label: 'Happy movies → music' },
]

export default function Bridge() {
  const [mood, setMood]     = useState('Energetic')
  const [domain, setDomain] = useState('music')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]   = useState(null)

  const submit = async () => {
    setLoading(true); setError(null)
    try {
      const res = await fetch(`${API_BASE}/bridge/recommend`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mood, domain }),
      })
      if (!res.ok) throw new Error((await res.json()).detail || 'Request failed')
      setResult(await res.json())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const loadExample = (ex) => {
    setMood(ex.mood); setDomain(ex.domain); setResult(null)
  }

  const cfg = MOOD_CONFIG[mood]
  const resCfg = result ? MOOD_CONFIG[result.target_mood] : null

  return (
    <div className="max-w-3xl mx-auto px-6 py-12">
      {/* Header */}
      <div className="mb-10">
        <div className="flex items-center gap-3 mb-3">
          <span className="text-4xl">🌉</span>
          <h1 className="text-3xl font-bold">MoodBridge</h1>
        </div>
        <p className="text-gray-400">
          Cross-domain mood mapping — detect a mood in one domain and bridge it
          to the other. Based on Russell's Valence-Arousal Circumplex.
        </p>
      </div>

      {/* Examples */}
      <div className="mb-8">
        <p className="label mb-2">Quick Examples</p>
        <div className="flex flex-wrap gap-2">
          {EXAMPLES.map(ex => (
            <button key={ex.label} onClick={() => loadExample(ex)} className="btn-secondary text-sm py-2">
              {ex.label}
            </button>
          ))}
        </div>
      </div>

      {/* Inputs */}
      <div className="card mb-6">
        <h2 className="font-semibold text-gray-300 mb-5">Source Input</h2>

        {/* Mood selector */}
        <div className="mb-6">
          <label className="label mb-3">Detected Mood</label>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            {MOODS.map(m => {
              const c = MOOD_CONFIG[m]
              return (
                <button
                  key={m} type="button" onClick={() => { setMood(m); setResult(null) }}
                  className={`p-3 rounded-xl border transition-all text-center ${
                    mood === m
                      ? `${c.bg} ${c.border} ${c.color}`
                      : 'bg-brand-surface border-brand-border text-gray-400 hover:text-white'
                  }`}
                >
                  <div className="text-2xl mb-1">{c.emoji}</div>
                  <div className="text-sm font-medium">{m}</div>
                </button>
              )
            })}
          </div>
        </div>

        {/* Domain selector */}
        <div>
          <label className="label mb-3">Source Domain</label>
          <div className="grid grid-cols-2 gap-3">
            {DOMAINS.map(d => (
              <button
                key={d} type="button" onClick={() => { setDomain(d); setResult(null) }}
                className={`p-4 rounded-xl border transition-all text-center ${
                  domain === d
                    ? 'bg-brand-primary/10 border-brand-primary text-brand-primary'
                    : 'bg-brand-surface border-brand-border text-gray-400 hover:text-white'
                }`}
              >
                <div className="text-2xl mb-1">{d === 'music' ? '🎵' : '🎬'}</div>
                <div className="text-sm font-medium capitalize">{d}</div>
              </button>
            ))}
          </div>
        </div>
      </div>

      {error && <p className="text-red-400 text-sm mb-4 bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3">{error}</p>}

      <button onClick={submit} disabled={loading} className="btn-primary w-full mb-8">
        {loading ? 'Bridging…' : 'Bridge Mood →'}
      </button>

      {/* Result */}
      {result && resCfg && (
        <div className="space-y-4">
          {/* Flow diagram */}
          <div className="card border border-brand-border">
            <p className="text-gray-500 text-xs uppercase tracking-widest mb-4 font-medium">Cross-Domain Mapping</p>
            <div className="flex items-center gap-4">
              {/* Source */}
              <div className={`flex-1 p-4 rounded-xl text-center ${cfg.bg} border ${cfg.border}`}>
                <p className="text-gray-400 text-xs mb-1 uppercase tracking-wide">{result.source_domain}</p>
                <div className="text-3xl mb-1">{cfg.emoji}</div>
                <p className={`font-bold text-lg ${cfg.color}`}>{result.source_mood}</p>
              </div>

              {/* Arrow */}
              <div className="flex flex-col items-center gap-1 shrink-0">
                <div className="text-2xl text-brand-primary">→</div>
                <p className="text-gray-600 text-xs">bridge</p>
              </div>

              {/* Target */}
              <div className={`flex-1 p-4 rounded-xl text-center ${resCfg.bg} border ${resCfg.border}`}>
                <p className="text-gray-400 text-xs mb-1 uppercase tracking-wide">{result.target_domain}</p>
                <div className="text-3xl mb-1">{resCfg.emoji}</div>
                <p className={`font-bold text-lg ${resCfg.color}`}>{result.target_mood}</p>
              </div>
            </div>
          </div>

          {/* Description */}
          <div className={`card border ${resCfg.border} ${resCfg.bg}`}>
            <p className="text-gray-400 text-sm uppercase tracking-wide mb-2">Mood Description</p>
            <p className="text-white font-medium">{result.description}</p>
          </div>

          {/* Explanation */}
          <div className="card border border-brand-border">
            <p className="text-gray-400 text-sm">
              A <span className={`font-semibold ${cfg.color}`}>{result.source_mood}</span> mood detected
              in <strong>{result.source_domain}</strong> maps to a{' '}
              <span className={`font-semibold ${resCfg.color}`}>{result.target_mood}</span> mood filter
              for <strong>{result.target_domain}</strong> recommendations — both occupy the same
              quadrant in Russell's Valence-Arousal Circumplex.
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
