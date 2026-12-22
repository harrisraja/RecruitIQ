import React from "react"
import { api } from "../api"

export default function Candidates({ jobs, people, run, refresh }) {
  function upload(event) {
    event.preventDefault()
    const form = event.currentTarget
    const data = new FormData(form)
    run(async () => {
      await api("/candidates", data)
      form.reset()
      await refresh()
    })
  }

  function update(id, status) {
    run(async () => {
      await api("/candidates/" + id, { status }, "PATCH")
      await refresh()
    })
  }

  if (!jobs.length) return <p>Create a job first.</p>
  return <>
    <h2>Add a candidate</h2>
    <form onSubmit={upload}>
      <label>Name<input name="name" required maxLength={100} /></label>
      <label>Job
        <select name="job_id" required>
          {jobs.map(j =>
            <option key={j.id} value={j.id}>{j.title} #{j.id}</option>
          )}
        </select>
      </label>
      <label>Resume (PDF, up to 5 MB)
        <input name="file" type="file" required accept=".pdf" />
      </label>
      <button>Upload resume</button>
    </form>
    <h2>Applications</h2>
    <div className="overflow-x-auto">
      <table>
        <thead><tr><th>Name</th><th>Job</th><th>Status</th></tr></thead>
        <tbody>{people.map(p =>
          <tr key={p.id}>
            <td>{p.name}</td><td>{p.title}</td>
            <td>
              <select value={p.status} aria-label={p.name + " status"}
                onChange={e => update(p.id, e.target.value)}>
                <option>New</option>
                <option>Reviewed</option>
                <option>Interview</option>
              </select>
            </td>
          </tr>
        )}</tbody>
      </table>
    </div>
  </>
}
