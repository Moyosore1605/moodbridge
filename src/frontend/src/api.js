/**
 * MoodBridge — API base URL helper
 *
 * - In development (npm run dev): Vite proxy forwards relative URLs to localhost:8000
 * - In production (Vercel):       VITE_API_URL is set to the Render backend URL
 */
export const API_BASE = import.meta.env.VITE_API_URL ?? ''

/**
 * Wrapper around fetch that prepends the API base URL.
 * Usage: apiFetch('/bridge/recommend', { method: 'POST', ... })
 */
export async function apiFetch(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options)
  return res
}