import React from "react"

export default function Dashboard({ jobs, people }) {
  const interviews = people.filter(p => p.status === "Interview")
  return <>
    <h2>Dashboard</h2>
    <p>Jobs posted: {jobs.length}</p>
    <p>Applications received: {people.length}</p>
    <p>At interview stage: {interviews.length}</p>
    <h2>Recent applications</h2>
    {!people.length && <p>Add a job, then upload a resume.</p>}
    {people.slice(0, 5).map(p =>
      <p key={p.id}>{p.name} - {p.title} ({p.status})</p>
    )}
  </>
}
