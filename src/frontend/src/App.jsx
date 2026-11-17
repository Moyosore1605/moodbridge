import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Home from './pages/Home'
import About from './pages/About'

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/"      element={<Home />} />
          <Route path="/about" element={<About />} />
        </Routes>
      </main>
      <footer className="text-center text-gray-600 text-sm py-6 border-t border-brand-border">
        MoodBridge · Cross-Domain Mood-Aware Recommender System
      </footer>
    </div>
  )
}
