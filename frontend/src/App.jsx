import React, { useEffect, useState } from "react"
import Dashboard from "./pages/Dashboard"
import Jobs from "./pages/Jobs"
import Candidates from "./pages/Candidates"
import Assistant from "./pages/Assistant"
import { api } from "./api"

const pages = { Dashboard, Jobs, Candidates, Assistant }

export default function App() {
  const [page, setPage] = useState("Dashboard")
  const [jobs, setJobs] = useState([])
  const [people, setPeople] = useState([])
  const [error, setError] = useState("")
  const [busy, setBusy] = useState(true)
  const Page = pages[page]

  async function refresh() {
    if (import.meta.env.PROD) await api("/session", {})
    const [j, p] = await Promise.all([api("/jobs"), api("/candidates")])
    setJobs(j)
    setPeople(p)
    return p
  }

  async function run(action) {
    setBusy(true)
    setError("")
    try {
      await action()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  useEffect(() => { run(refresh) }, [])

  return <main className="mx-auto max-w-4xl p-5">
    <h1>RecruitIQ</h1>
    {import.meta.env.PROD && <p>Demo only. Use fictional resumes. Your data is temporary and tied to this browser.</p>}
    <nav className="flex flex-wrap gap-2">
      {Object.keys(pages).map(name =>
        <button key={name} disabled={busy}
          className={name === page ? "active" : ""}
          onClick={() => { setPage(name); setError("") }}>
          {name}
        </button>
      )}
    </nav>
    {error && <p role="alert">{error}</p>}
    {busy && <p>Working...</p>}
    <fieldset disabled={busy}>
      <Page {...{ jobs, people, run, refresh }} />
    </fieldset>
  </main>
}
