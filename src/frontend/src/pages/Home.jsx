import { useState } from 'react'
import { API_BASE } from '../api' 


const MOOD_CONFIG = {
  Happy:     { emoji: '😊', color: 'text-mood-happy',     bg: 'bg-mood-happy/10',     border: 'border-mood-happy/30',     desc: 'Uplifting & joyful' },
  Energetic: { emoji: '⚡', color: 'text-mood-energetic', bg: 'bg-mood-energetic/10', border: 'border-mood-energetic/30', desc: 'Intense & adrenaline-driven' },
  Sad:       { emoji: '🌧', color: 'text-mood-sad',       bg: 'bg-mood-sad/10',       border: 'border-mood-sad/30',       desc: 'Melancholic & reflective' },
  Calm:      { emoji: '🍃', color: 'text-mood-calm',      bg: 'bg-mood-calm/10',      border: 'border-mood-calm/30',      desc: 'Peaceful & contemplative' },
}

const PROMPTS = [
  "I feel really happy and want to celebrate",
  "I'm feeling low and need something to relate to",
  "I need to get pumped up for the gym",
  "I want to relax and wind down after a long day",
  "I'm feeling nostalgic and a little sad",
  "I'm in a great mood and full of energy",
]

const TMDB_FALLBACK = "https://via.placeholder.com/300x450/1a1d27/6c63ff?text=No+Poster"

export default function Home() {
  const [text, setText]     = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError]   = useState(null)

  const submit = async (inputText) => {
    const query = inputText || text
    if (!query.trim()) return
    setLoading(true); setError(null); setResult(null)
    try {
      const res = await fetch(`${API_BASE}/recommend`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: query, n_movies: 5, n_music: 5 }),
      })
      if (!res.ok) throw new Error((await res.json()).detail || 'Request failed')
      setResult(await res.json())
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const cfg = result ? MOOD_CONFIG[result.mood] : null

  return (
    <div className="max-w-6xl mx-auto px-6 py-12">

      {/* Hero */}
      {!result && (
        <div className="text-center mb-12">
          <h1 className="text-5xl font-extrabold mb-4">
            How are you <span className="text-brand-primary">feeling</span>?
          </h1>
          <p className="text-gray-400 text-lg max-w-xl mx-auto">
            Tell MoodBridge how you feel — get music and movies that match your mood instantly.
          </p>
        </div>
      )}

      {/* Input */}
      <div className="max-w-2xl mx-auto mb-8">
        <div className="relative">
          <textarea
            rows={3}
            value={text}
            onChange={e => setText(e.target.value)}
            onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submit() } }}
            placeholder="e.g. I feel really happy and want to celebrate…"
            className="input-field resize-none pr-16 text-base"
          />
          <button
            onClick={() => submit()}
            disabled={loading || !text.trim()}
            className="absolute bottom-3 right-3 bg-brand-primary hover:bg-opacity-90 disabled:opacity-40
                       text-white rounded-lg px-4 py-2 text-sm font-semibold transition-all"
          >
            {loading ? '…' : '→'}
          </button>
        </div>

        {/* Quick prompts */}
        {!result && (
          <div className="mt-4">
            <p className="text-gray-500 text-xs mb-2 uppercase tracking-wide">Try one of these</p>
            <div className="flex flex-wrap gap-2">
              {PROMPTS.map(p => (
                <button key={p} onClick={() => { setText(p); submit(p) }}
                  className="text-xs text-gray-400 hover:text-white bg-brand-surface hover:bg-brand-card
                             border border-brand-border rounded-full px-3 py-1.5 transition-colors">
                  {p}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {error && (
        <p className="max-w-2xl mx-auto text-red-400 text-sm bg-red-400/10 border border-red-400/20 rounded-xl px-4 py-3 mb-6">
          {error}
        </p>
      )}

      {/* Loading */}
      {loading && (
        <div className="text-center py-16">
          <div className="inline-block w-10 h-10 border-4 border-brand-primary border-t-transparent rounded-full animate-spin mb-4" />
          <p className="text-gray-400">Detecting your mood…</p>
        </div>
      )}

      {/* Results */}
      {result && cfg && (
        <div>
          {/* Mood banner */}
          <div className={`card border ${cfg.border} ${cfg.bg} mb-8 flex items-center gap-5`}>
            <span className="text-5xl">{cfg.emoji}</span>
            <div className="flex-1">
              <p className="text-gray-400 text-sm mb-0.5">Detected mood for: <em className="text-gray-300">"{result.input_text}"</em></p>
              <h2 className={`text-3xl font-bold ${cfg.color}`}>{result.mood}</h2>
              <p className="text-gray-400 text-sm">{cfg.desc}</p>
            </div>
            <button onClick={() => { setResult(null); setText('') }}
              className="btn-secondary text-sm py-2">
              Try again
            </button>
          </div>

          <div className="grid lg:grid-cols-2 gap-8">
            {/* Music */}
            <div>
              <div className="flex items-center gap-2 mb-4">
                <span className="text-2xl">🎵</span>
                <h3 className="text-xl font-bold">Music Picks</h3>
                <span className="text-gray-500 text-sm ml-auto">{result.songs.length} tracks</span>
              </div>
              <div className="space-y-3">
                {result.songs.map((song, i) => (
                  <a key={i} href={song.spotify_url} target="_blank" rel="noopener noreferrer"
                    className="card border border-brand-border hover:border-brand-primary/50 flex items-center gap-4
                               transition-all hover:-translate-y-0.5 group">
                    {song.album_art ? (
                      <img src={song.album_art} alt={song.track_name}
                        className="w-14 h-14 rounded-lg object-cover shrink-0"
                        onError={e => { e.target.style.display='none' }} />
                    ) : (
                      <div className="w-14 h-14 rounded-lg bg-brand-surface flex items-center justify-center shrink-0">
                        <span className="text-2xl">🎵</span>
                      </div>
                    )}
                    <div className="flex-1 min-w-0">
                      <p className="font-semibold text-white truncate group-hover:text-brand-primary transition-colors">
                        {song.track_name}
                      </p>
                      <p className="text-gray-400 text-sm truncate">{song.artist}</p>
                    </div>
                    <span className="text-green-500 text-xs font-medium shrink-0">Spotify ↗</span>
                  </a>
                ))}
              </div>
            </div>

            {/* Movies */}
            <div>
              <div className="flex items-center gap-2 mb-4">
                <span className="text-2xl">🎬</span>
                <h3 className="text-xl font-bold">Movie Picks</h3>
                <span className="text-gray-500 text-sm ml-auto">{result.movies.length} films</span>
              </div>
              <div className="space-y-3">
                {result.movies.map((movie, i) => (
                  <div key={i} className="card border border-brand-border flex items-start gap-4">
                    <img
                      src={movie.poster_path || TMDB_FALLBACK}
                      alt={movie.title}
                      className="w-14 h-20 rounded-lg object-cover shrink-0"
                      onError={e => { e.target.src = TMDB_FALLBACK }}
                    />
                    <div className="flex-1 min-w-0">
                      <div className="flex items-start justify-between gap-2">
                        <p className="font-semibold text-white leading-tight">{movie.title}</p>
                        <span className="text-yellow-400 text-sm font-bold shrink-0">
                          ★ {movie.vote_average}
                        </span>
                      </div>
                      <p className="text-gray-500 text-xs mt-0.5 mb-1.5">{movie.genres}</p>
                      <p className="text-gray-400 text-xs leading-relaxed line-clamp-2">{movie.overview}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
