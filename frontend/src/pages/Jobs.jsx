import React from "react"
import { api } from "../api"

export default function Jobs({ jobs, run, refresh }) {
  function save(event) {
    event.preventDefault()
    const form = event.currentTarget
    const data = Object.fromEntries(new FormData(form))
    run(async () => {
      await api("/jobs", data)
      form.reset()
      await refresh()
    })
  }

  return <>
    <h2>Add a job</h2>
    <form onSubmit={save}>
      <label>Job title
        <input name="title" required maxLength={100} />
      </label>
      <label>Job description
        <textarea name="description" rows={4} required maxLength={4000} />
      </label>
      <button>Save job</button>
    </form>
    <h2>All jobs</h2>
    {!jobs.length && <p>No jobs yet.</p>}
    {jobs.map(job => <article key={job.id}>
      <strong>{job.title}</strong>
      <p className="whitespace-pre-wrap">{job.description}</p>
    </article>)}
  </>
}
