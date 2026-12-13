# DESIGN

## The problem, in my own words
A small software company spends its time on three slow jobs: finding answers in a help center, replying to customer emails, and turning vague client meetings into quotes. Code is the fast part now. I built one system for the slow parts: a shared knowledge service (Task 1) plus two apps that use it (Tasks 2 and 3). Tasks 2 and 3 only call Task 1 over HTTP, so any business could plug in its own help center.

## How the three tasks connectHelp center (sitemap, 1,560 articles + screenshots)
| daily update (Windows Task Scheduler)
v
+--------------------------------+
| Task 1 Knowledge Brain | Python, FastAPI
| keyword index + local vectors | /query /search /escalations /health
+--------+---------------+-------+
^ ^
/query /search
| |
+--------+-------+ +---+------------------+
| Task 2 Inbox | | Task 3 Meeting->Scope |
| TypeScript | | Python |
+----------------+ +-----------------------+
human reviews human approval, change report
every draft against the approved baseline

## Features I chose, and why
**Task 1.** A slow crawler (1.5 s between requests, retries, saved pages are skipped) because the first read must not overload the help center. Hybrid search (keyword plus meaning) because it scored 9/10 against 8/10 for keyword alone. An answer without a cited source counts as "I don't know", because a fluent but unsupported answer is the worst failure. Unanswered questions go to an expert desk, and the approved answer becomes searchable. A daily job re-reads the sitemap, fetches only changed pages and refuses to delete anything if the sitemap looks broken (under 80% of known pages).

**Task 2.** A model sorts each email into seven kinds. Refunds, complaints, quotes and project requests only ever get a holding reply, because money and promises need a person. Only how-to and troubleshooting emails get a drafted answer from Task 1. Every send, edit and rejection is logged. A kind may auto-send only after 20 unedited drafts in a row, only for how-to and troubleshooting, only when the draft cites a source, and a person still checks every fifth one.

**Task 3.** A chain of small steps: requirements from the transcript with an exact quote each, deadline and budget pulled out by plain text matching, a feasibility check through Task 1, estimate and proposal, then approval. Approval stores a hash of the exact proposal text, so editing it afterwards blocks sending. A follow-up meeting is compared with the approved baseline, never with an unapproved draft.

## Agents
Each step has one job and one output, but they are separate model calls in a pipeline, not independent autonomous agents: analyst, feasibility check, constraint extractor, estimator and proposal writer, change comparer, and the human approver.

## Models
Everything runs locally through Ollama: qwen2.5:7b for text, qwen2.5vl:3b for screenshots, bge-small for embeddings. I used local models because I had no Claude API credit during the build. I compared qwen2.5:3b and 7b on my first 20 emails: 15/20 with 2 risky misses against 19/20 with none, so I chose 7b. **Claude is not used yet.** `llm.py` has a Claude path (`LLM_PROVIDER=anthropic`) that I never tested, so this submission does not meet the rule that Claude sits at the centre.
TODO-BUSINESSLABS: write here what BusinessLabs replied about Claude credits and the AI tool rule, or "no reply received".

## Features I dropped, and why
- A Task 3 screen: I ran out of time and demonstrate it from the terminal.
- Describing all screenshots: about 30 were processed, because a laptop model is slow. The pipeline is resumable, so it can continue.
- Real email sending: sending is simulated.
- Testing the auto-send path with real data: the rule is coded but never reached 20 in a row.
- Comparing models for Tasks 1 and 3, and any Claude comparison.

## What breaks
- Wording far from the article fails: "import 300 members from Excel" is refused because the article says CSV. Two prompt rewrites tried to fix this and made things worse (see EVALS.md).
- Answers take about 29 s on my laptop.
- The change report once reported "city filter removed" when the client said the opposite, and listed one request twice. A person must read it.
- Estimates are model guesses with no reference estimate. The first draft said 137 hours for a client who wanted to spend little.
- The meeting about a candle shop does not match a directory help center, so its feasibility results are weak.
- The 50 emails are partly AI-drafted and the three transcripts were drafted with AI help, not recorded with a friend.
TODO-DISCLOSE: write which emails and transcripts you rewrote yourself.

## What I would build next
Run the same tests with Claude and compare cost and speed. Describe every screenshot. Add a screen for Task 3. Rewrite the three meetings from real recorded role-plays. Test the auto-send rule with a long run of real reviewed emails.
