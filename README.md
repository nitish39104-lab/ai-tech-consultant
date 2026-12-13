# AI Tech Consultant

One system that knows a software product, drafts replies to customer emails, and turns client meetings into scopes of work. Tasks 2 and 3 use Task 1 only through its HTTP API.

| Task | What it does | Stack |
|---|---|---|
| 1 Knowledge Brain | Reads a help center, answers with sources, refuses when unsure, sends gaps to a human expert | Python, FastAPI, SQLite, local embeddings |
| 2 Inbox Agent | Sorts emails, drafts replies from Task 1, human review, learns from edits | TypeScript, Node |
| 3 Meeting to Scope | Transcript to requirements, feasibility check via Task 1, estimate, proposal, change report, enforced approval | Python |

## Prerequisites (Windows, PowerShell)
- Python 3.10+, Node.js 20+, Git
- [Ollama](https://ollama.com) with: `ollama pull qwen2.5:7b` and `ollama pull qwen2.5vl:3b` (screenshots)
- Internet for the first run

## Run
git clone <this repo>
cd ai-tech-consultant
.\start.ps1
First run downloads about 1,560 help articles (1.5 s apart, resumable) and builds the search index. This takes hours. Later runs start in under a minute.

- Knowledge Brain chat and expert desk: http://localhost:8501
- Inbox Agent review screen: http://127.0.0.1:3000
- API documentation: http://127.0.0.1:8000/docs

Task 3 runs from the terminal:cd task3-meeting-to-scope
python -m venv .venv; .venv\Scripts\activate; pip install -r requirements.txt
python analyse.py meetingA.txt
python constraints.py meetingA meetingA.txt
python propose.py draft meetingA
python propose.py approve meetingA Nitish
python changes.py meetingA meetingC.txt
`propose.py send` is blocked until a person approves the exact text.

## Configuration
No keys are needed: models run locally through Ollama. To use Claude instead, put `LLM_PROVIDER=anthropic` and `ANTHROPIC_API_KEY=...` in `task1-knowledge-brain/.env` (written but not tested yet). Never commit `.env`.

## Tests
- Task 1: `python eval_search.py`, `python eval_answers.py`
- Task 2: `cd task2-inbox-agent; npx tsx src/evaluate.ts; npx tsx src/eval-model.ts qwen2.5:7b`
- Task 3: `python eval_task3.py`
- Daily update: `python update.py` (scheduled with Windows Task Scheduler)

## Honest limits
Only local models were used, not Claude. Only about 30 screenshots are described. Some emails and all three meeting transcripts were drafted with AI help. See DESIGN.md and EVALS.md.
