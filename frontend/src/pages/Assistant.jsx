import React, { useState } from "react"
import { api } from "../api"

export default function Assistant({ people, run, refresh }) {
  const [result, setResult] = useState(null)

  const [selected, setSelected] = useState("")
  function ask(event) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    const candidate = people.find(p => String(p.id) === data.get("id"))
    const search = id => api("/candidates/" + id + "/ask", {
      question: data.get("question"),
      use_ai: data.has("ai")
    })
    setResult(null)
    run(async () => {
      try {
        setResult(await search(candidate.id))
      } catch (error) {
        if (![401, 404].includes(error.status)) throw error
        const current = await refresh()
        // Only retry a known demo profile. Never substitute another uploaded resume.
        const match = candidate.sample && current.find(p =>
          p.sample && p.name === candidate.name && p.title === candidate.title
        )
        setSelected(match ? String(match.id) : "")
        if (!match) throw new Error("This resume is no longer available. Please select or upload it again.")
        setResult(await search(match.id))
      }
    })
  }

  if (!people.length) return <p>Upload a resume first.</p>
  return <>
    <h2>Search a resume</h2>
    <form onSubmit={ask} onChange={() => setResult(null)}>
      <label>Candidate
        <select name="id" value={selected || people[0].id}
          onChange={event => setSelected(event.target.value)}>
          {people.map(p =>
            <option key={p.id} value={p.id}>
              {p.name} - {p.title} #{p.id}
            </option>
          )}
        </select>
      </label>
      <label>Keyword or question
        <input name="question" placeholder="Python projects"
          maxLength={400} required />
      </label>
      <label>
        <input type="checkbox" name="ai" /> Send my question and
        matching resume passages to Groq for an AI answer
      </label>
      <button>Search</button>
    </form>
    {result && <section>
      <p className="whitespace-pre-wrap">{result.answer}</p>
      {result.matches.map((item, i) => <article key={i}>
        <strong>Page {item.page}</strong>
        <p>{item.text}</p>
      </article>)}
    </section>}
  </>
}
