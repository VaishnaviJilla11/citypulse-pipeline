import { useEffect, useState } from 'react'
import './product.css'

const API = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8030'

type Observation = { city: string; observed_at: string; temperature_c: number; humidity_pct: number; pm25: number }
type Summary = { count: number; latest_observed_at: string | null; average_temperature_c: number | null; average_humidity_pct: number | null; average_pm25: number | null; freshness: string }

export default function App() {
  const [summary, setSummary] = useState<Summary | null>(null)
  const [rows, setRows] = useState<Observation[]>([])

  async function load() {
    const [summaryResponse, observationsResponse] = await Promise.all([fetch(`${API}/summary`), fetch(`${API}/observations?limit=20`)])
    setSummary(await summaryResponse.json())
    setRows(await observationsResponse.json())
  }

  async function seed() {
    await fetch(`${API}/ingest`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify([
        { city: 'Hyderabad', observed_at: new Date().toISOString(), temperature_c: 27.4, humidity_pct: 58, pm25: 38.2, source: 'demo-feed' },
        { city: 'Bengaluru', observed_at: new Date().toISOString(), temperature_c: 23.1, humidity_pct: 64, pm25: 21.8, source: 'demo-feed' },
      ]),
    })
    await load()
  }

  useEffect(() => { load() }, [])

  return (
    <main className="city-shell">
      <header><div className="wordmark"><span>CP</span> CityPulse</div><button onClick={seed}>Add live demo reading</button></header>
      <section className="city-content">
        <div className="title-row"><div><p>Environmental operations</p><h1>Urban conditions</h1></div><span className={summary?.freshness === 'fresh' ? 'fresh' : 'stale'}>{summary?.freshness || 'loading'}</span></div>
        <div className="metric-grid">
          <article><span>Observations</span><b>{summary?.count ?? 0}</b><small>Validated records</small></article>
          <article><span>Temperature</span><b>{summary?.average_temperature_c?.toFixed(1) ?? '--'}°C</b><small>Recorded average</small></article>
          <article><span>Humidity</span><b>{summary?.average_humidity_pct?.toFixed(0) ?? '--'}%</b><small>Recorded average</small></article>
          <article><span>PM2.5</span><b>{summary?.average_pm25?.toFixed(1) ?? '--'}</b><small>µg/m³ average</small></article>
        </div>
        <section className="reading-table"><div className="table-head"><h2>Recent readings</h2><span>{rows.length} rows</span></div>
          <div className="table-scroll"><table><thead><tr><th>City</th><th>Observed</th><th>Temperature</th><th>Humidity</th><th>PM2.5</th></tr></thead>
            <tbody>{rows.map((row, index) => <tr key={`${row.city}-${row.observed_at}-${index}`}><td>{row.city}</td><td>{new Date(row.observed_at).toLocaleString()}</td><td>{row.temperature_c.toFixed(1)}°C</td><td>{row.humidity_pct.toFixed(0)}%</td><td>{row.pm25.toFixed(1)}</td></tr>)}</tbody>
          </table></div>
        </section>
      </section>
    </main>
  )
}
