const MOODS = [
  { name: 'Happy',     emoji: '😊', color: 'text-mood-happy',     bg: 'bg-mood-happy/10',     border: 'border-mood-happy/20',     desc: 'High valence · Low-medium arousal. Feel-good, uplifting, joyful.' },
  { name: 'Energetic', emoji: '⚡', color: 'text-mood-energetic', bg: 'bg-mood-energetic/10', border: 'border-mood-energetic/20', desc: 'High arousal · Neutral valence. Intense, fast-paced, adrenaline-driven.' },
  { name: 'Sad',       emoji: '🌧', color: 'text-mood-sad',       bg: 'bg-mood-sad/10',       border: 'border-mood-sad/20',       desc: 'Low valence · Low arousal. Melancholic, heavy, emotionally weighted.' },
  { name: 'Calm',      emoji: '🍃', color: 'text-mood-calm',      bg: 'bg-mood-calm/10',      border: 'border-mood-calm/20',      desc: 'Low arousal · Neutral/positive valence. Peaceful, slow, contemplative.' },
]

const STEPS = [
  { icon: '💬', title: 'You describe your mood', desc: 'Type how you feel in plain text — no forms, no sliders.' },
  { icon: '🧠', title: 'MoodBridge detects your mood', desc: 'Your text is mapped to one of four quadrants in Russell\'s Valence-Arousal Circumplex.' },
  { icon: '🎵', title: 'Music model labels songs', desc: 'An XGBoost classifier trained on 278k Spotify tracks assigns mood labels using 9 audio features.' },
  { icon: '🎬', title: 'Movie model labels films', desc: 'A second XGBoost model (90.4% accuracy) labels TMDB movies using metadata and TF-IDF text features.' },
  { icon: '🌉', title: 'Bridge returns recommendations', desc: 'Songs and movies sharing your mood quadrant are retrieved and returned simultaneously.' },
]

export default function About() {
  return (
    <div className="max-w-4xl mx-auto px-6 py-12">
      <div className="mb-12">
        <h1 className="text-4xl font-bold mb-3">About MoodBridge</h1>
        <p className="text-gray-400 text-lg">
          A cross-domain mood-aware recommender system built as a final year project.
        </p>
      </div>

      {/* How it works */}
      <div className="mb-12">
        <h2 className="text-2xl font-bold mb-6">How It Works</h2>
        <div className="space-y-4">
          {STEPS.map((s, i) => (
            <div key={i} className="card border border-brand-border flex items-start gap-4">
              <div className="w-10 h-10 rounded-xl bg-brand-primary/10 border border-brand-primary/20
                              flex items-center justify-center text-xl shrink-0">
                {s.icon}
              </div>
              <div>
                <p className="font-semibold text-white mb-0.5">{s.title}</p>
                <p className="text-gray-400 text-sm">{s.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Mood taxonomy */}
      <div className="mb-12">
        <h2 className="text-2xl font-bold mb-2">Russell's Valence-Arousal Circumplex</h2>
        <p className="text-gray-400 mb-6">The four mood quadrants used across both domains.</p>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {MOODS.map(m => (
            <div key={m.name} className={`card border ${m.border} ${m.bg} text-center`}>
              <div className="text-4xl mb-2">{m.emoji}</div>
              <h3 className={`text-lg font-bold mb-2 ${m.color}`}>{m.name}</h3>
              <p className="text-gray-400 text-xs leading-relaxed">{m.desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Tech stack */}
      <div className="card border border-brand-border">
        <h2 className="text-xl font-bold mb-4">Tech Stack</h2>
        <div className="grid md:grid-cols-2 gap-6 text-sm">
          <div>
            <p className="text-gray-500 uppercase tracking-wide text-xs mb-2">Backend</p>
            <ul className="space-y-1 text-gray-300">
              <li>Python · scikit-learn · XGBoost</li>
              <li>FastAPI · Uvicorn</li>
              <li>TF-IDF · MaxAbsScaler · scipy.sparse</li>
              <li>TMDB dataset · Spotify 278k dataset</li>
            </ul>
          </div>
          <div>
            <p className="text-gray-500 uppercase tracking-wide text-xs mb-2">Frontend</p>
            <ul className="space-y-1 text-gray-300">
              <li>React 18 · Vite</li>
              <li>Tailwind CSS</li>
              <li>React Router</li>
            </ul>
          </div>
        </div>
        <div className="mt-4 pt-4 border-t border-brand-border">
          <p className="text-gray-500 text-xs">
            Movie classifier accuracy: <span className="text-white font-semibold">90.44%</span> ·
            Music classifier trained on <span className="text-white font-semibold">278,000</span> tracks ·
            Movie dataset: <span className="text-white font-semibold">77,000+</span> films labelled
          </p>
        </div>
      </div>
    </div>
  )
}
