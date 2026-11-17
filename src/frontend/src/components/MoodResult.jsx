const MOOD_CONFIG = {
  Happy:     { color: 'text-mood-happy',     bg: 'bg-mood-happy/10',     border: 'border-mood-happy/30',     emoji: '😊', desc: 'High valence · Uplifting & joyful' },
  Energetic: { color: 'text-mood-energetic', bg: 'bg-mood-energetic/10', border: 'border-mood-energetic/30', emoji: '⚡', desc: 'High arousal · Intense & adrenaline-driven' },
  Sad:       { color: 'text-mood-sad',       bg: 'bg-mood-sad/10',       border: 'border-mood-sad/30',       emoji: '🌧', desc: 'Low valence · Melancholic & heavy' },
  Calm:      { color: 'text-mood-calm',      bg: 'bg-mood-calm/10',      border: 'border-mood-calm/30',      emoji: '🍃', desc: 'Low arousal · Peaceful & contemplative' },
}

const BAR_COLORS = {
  Happy:     'bg-mood-happy',
  Energetic: 'bg-mood-energetic',
  Sad:       'bg-mood-sad',
  Calm:      'bg-mood-calm',
}

export default function MoodResult({ result, subtitle }) {
  if (!result) return null
  const cfg = MOOD_CONFIG[result.mood]

  return (
    <div className={`card border ${cfg.border} mt-6`}>
      {/* Header */}
      <div className={`flex items-center gap-4 p-4 rounded-xl ${cfg.bg} mb-5`}>
        <span className="text-5xl">{cfg.emoji}</span>
        <div>
          {subtitle && <p className="text-gray-400 text-sm mb-0.5">{subtitle}</p>}
          <h2 className={`text-3xl font-bold ${cfg.color}`}>{result.mood}</h2>
          <p className="text-gray-400 text-sm mt-0.5">{cfg.desc}</p>
        </div>
        <div className="ml-auto text-right">
          <p className="text-gray-500 text-xs uppercase tracking-wide">Confidence</p>
          <p className={`text-2xl font-bold ${cfg.color}`}>
            {(result.confidence * 100).toFixed(1)}%
          </p>
          <p className="text-gray-500 text-xs mt-0.5">{result.model}</p>
        </div>
      </div>

      {/* Probability bars */}
      <div className="space-y-3">
        <p className="text-gray-500 text-xs uppercase tracking-wide font-medium">Mood Probabilities</p>
        {Object.entries(result.probabilities)
          .sort(([, a], [, b]) => b - a)
          .map(([mood, prob]) => (
            <div key={mood}>
              <div className="flex justify-between text-sm mb-1">
                <span className={mood === result.mood ? 'font-semibold text-white' : 'text-gray-400'}>
                  {mood}
                </span>
                <span className={mood === result.mood ? 'font-semibold text-white' : 'text-gray-500'}>
                  {(prob * 100).toFixed(1)}%
                </span>
              </div>
              <div className="h-2 bg-brand-surface rounded-full overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-700 ${BAR_COLORS[mood]}`}
                  style={{ width: `${(prob * 100).toFixed(1)}%` }}
                />
              </div>
            </div>
          ))}
      </div>
    </div>
  )
}
