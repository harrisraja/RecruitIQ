# RecruitIQ - Recruitment Management System

This is a recruitment management system I made using React, FastAPI and SQLite. You can add a job, upload resumes for that job and keep track of which applications you've reviewed and who's at the interview stage.

I also added an assistant to search inside a resume. For example, if you want to know where someone used Python, you can search for "Python" and see the part of the resume where they mentioned it along with the page number.

<br>

## Try it

Live demo: https://recruitiq-harrisraja.up.railway.app/

The live demo uses temporary data for each browser session. Please use fictional resumes only.

<br>

## Screenshot

<img width="100%" alt="RecruitIQ dashboard showing four sample applications" src="docs/dashboard.png" />

<br>

## What it can do

- Add a job with a title and description
- Select a job and upload a candidate's resume as a PDF
- Change the application status to New, Reviewed or Interview
- See the recent applications and how many people are at the interview stage
- Search a resume by keyword or ask a question like "What projects did they build using Python?"

The search works without an API key. If you tick the Groq checkbox, the app sends your question and the matching parts of the resume to Groq to get an answer.

## Tech used

- React and Tailwind CSS for the frontend
- Python (FastAPI) and SQLite for the backend
- PyMuPDF to read the resumes
- BM25 to find the parts that match your search
- LangGraph, LangChain and Groq for the assistant

## How to run it

You need Python 3.11 and Node.js 22.12 or later. I used PowerShell on Windows.

```powershell
git clone https://github.com/harrisraja/RecruitIQ.git
cd RecruitIQ
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

If you want to try the AI part, copy `backend/.env.example` to `backend/.env` and add your [Groq API key](https://console.groq.com) next to `GROQ_API_KEY=`.

Start the backend from the RecruitIQ folder.

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Keep it running and open another terminal in the RecruitIQ folder.

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open http://localhost:5173 in your browser.

The sample data is added automatically if you have no jobs yet. Add a job under Jobs, then go to Candidates and upload a sample PDF. You should be able to select the text in the PDF since the app can't read scanned images.

## Folder structure

```
backend/main.py      - starts the FastAPI app
backend/routes.py    - jobs, candidates and resume search
backend/database.py  - creates the SQLite tables
backend/models.py    - checks the data sent from the forms
backend/ai/          - reads the PDF, searches it and gets the answer
frontend/src/pages/  - Dashboard, Jobs, Candidates and Assistant
frontend/src/api.js  - connects React to the backend
```

When you run it locally, the app saves the PDFs in `backend/uploads/` and the extracted text in `backend/recruit.db`. The hosted demo stores the extracted text but does not keep the PDF file.

## Made by

Harris Raja - [GitHub](https://github.com/harrisraja)
