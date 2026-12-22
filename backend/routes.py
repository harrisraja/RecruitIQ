from uuid import uuid4
from fastapi import APIRouter, Form, HTTPException, UploadFile

from ai.graph import assistant
from ai.tools import extract_pdf
from database import add_samples, database, UPLOADS, visitor
from models import Job, Question, Update

router = APIRouter()


@router.get("/jobs")
def jobs():
    with database() as db:
        add_samples(db)
        rows = db.execute("SELECT id, title, description FROM jobs WHERE owner=? ORDER BY id DESC", (visitor.get(),))
        return [dict(row) for row in rows]


@router.post("/jobs", status_code=201)
def create_job(job: Job):
    with database() as db:
        row = db.execute(
            "INSERT INTO jobs(title, description, owner) VALUES (?, ?, ?)",
            (job.title, job.description, visitor.get())
        )
        return {"id": row.lastrowid}


@router.get("/candidates")
def candidates():
    with database() as db:
        add_samples(db)
        rows = db.execute("""
            SELECT c.id, c.name, c.job_id, c.status, j.title, (c.filename = '') AS sample
            FROM candidates c JOIN jobs j ON c.job_id = j.id
            WHERE j.owner = ? ORDER BY c.id DESC
        """, (visitor.get(),))
        return [dict(row) for row in rows]


@router.post("/candidates", status_code=201)
def upload(file: UploadFile, job_id: int = Form(),
           name: str = Form(max_length=100)):
    if not name.strip():
        raise HTTPException(400, "Enter a name.")
    data, text = extract_pdf(file)
    path = UPLOADS / (uuid4().hex + ".pdf")
    try:
        with database() as db:
            sql = "SELECT id FROM jobs WHERE id = ? AND owner = ?"
            if not db.execute(sql, (job_id, visitor.get())).fetchone():
                raise HTTPException(404, "Job missing.")
            if visitor.get() == "local":
                path.write_bytes(data)
            row = db.execute("""
                INSERT INTO candidates(job_id, name, filename, resume)
                VALUES (?, ?, ?, ?)
            """, (job_id, name.strip(), path.name, text))
            return {"id": row.lastrowid}
    except Exception:
        path.unlink(missing_ok=True)
        raise


@router.patch("/candidates/{cid}")
def update(cid: int, body: Update):
    with database() as db:
        row = db.execute(
            "UPDATE candidates SET status = ? WHERE id = ? "
            "AND job_id IN (SELECT id FROM jobs WHERE owner=?)",
            (body.status, cid, visitor.get())
        )
        if not row.rowcount:
            raise HTTPException(404, "Candidate missing.")
        return {"status": body.status}


@router.post("/candidates/{cid}/ask")
def ask(cid: int, body: Question):
    with database() as db:
        row = db.execute(
            "SELECT resume FROM candidates WHERE id = ? "
            "AND job_id IN (SELECT id FROM jobs WHERE owner=?)", (cid, visitor.get())
        ).fetchone()
    if not row:
        raise HTTPException(404, "Candidate missing.")
    result = assistant.invoke({
        "resume": row["resume"], **body.model_dump()
    })
    return {"answer": result["answer"], "matches": result["matches"]}
