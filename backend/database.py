import sqlite3
from contextvars import ContextVar

from contextlib import contextmanager
from pathlib import Path

visitor = ContextVar("visitor", default="local")
ROOT = Path(__file__).resolve().parent
UPLOADS = ROOT / "uploads"


@contextmanager
def database():
    db = sqlite3.connect(ROOT / "recruit.db")
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def setup():
    UPLOADS.mkdir(exist_ok=True)
    with database() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                owner TEXT NOT NULL DEFAULT 'local'
            );
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY,
                job_id INTEGER NOT NULL REFERENCES jobs(id),
                name TEXT NOT NULL,
                filename TEXT NOT NULL,
                resume TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'New'
            );
        """)
        if "owner" not in {r["name"] for r in db.execute("PRAGMA table_info(jobs)")}:
            db.execute("ALTER TABLE jobs ADD COLUMN owner TEXT NOT NULL DEFAULT 'local'")
        db.execute("CREATE INDEX IF NOT EXISTS jobs_owner ON jobs(owner)")


def add_samples(db):
    """Populate an empty workspace once, even if both lists load together."""
    owner = visitor.get()
    query = "SELECT 1 FROM jobs WHERE owner = ? LIMIT 1"
    if db.execute(query, (owner,)).fetchone():
        return
    db.execute("BEGIN IMMEDIATE")
    if db.execute(query, (owner,)).fetchone():
        return

    def job(title, description):
        return db.execute(
            "INSERT INTO jobs(title, description, owner) VALUES (?, ?, ?)",
            (title, description, owner)
        ).lastrowid

    web = job("Frontend Developer", "Build responsive React pages, connect forms to REST APIs and test keyboard navigation.")
    intern = job("Python Intern", "Build small APIs with FastAPI, write SQLite queries and test them using pytest.")
    samples = [
        (web, "Harish Kumar", "New",
         "Harish Kumar | Frontend Developer. Built a responsive college event calendar "
         "with JavaScript, HTML and CSS. Added date filters and a mobile registration form."),
        (intern, "Sara Ali", "Reviewed",
         "Sara Ali | Python Intern. Built a stock tracker in Python and SQLite. "
         "Used pandas to import product lists from CSV and pytest to check low stock alerts."),
        (web, "Kavin Raj", "Interview",
         "Kavin Raj | Frontend Developer. Built a React booking page for a sports club. "
         "Connected it to a REST API and tested keyboard navigation with Playwright."),
        (intern, "Ananya Rao", "New",
         "Ananya Rao | Python Intern. Built a library management system using Python, "
         "FastAPI and SQLite. Wrote endpoints for issuing and returning books. "
         "Added pytest tests to prevent issuing a book twice.")
    ]
    db.executemany(
        "INSERT INTO candidates(job_id, name, status, resume, filename) "
        "VALUES (?, ?, ?, ?, '')", samples
    )
