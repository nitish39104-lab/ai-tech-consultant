# EVALS

All numbers below were measured on my own laptop. Anything marked PENDING has not been run yet.

## Task 1: Knowledge Brain

Corpus: 11,395 text chunks from the help center, plus 32 screenshot descriptions (about 30 screenshots only; the rest are not processed).

### Retrieval (10 questions, right article in top 6)
| Method | Score |
|---|---|
| Keyword search | 8/10 |
| Hybrid (keyword + meaning) | 9/10 |

Before the full download (4,629 chunks) both scored 9/10. One run showed 5/10 for hybrid because the vectors were stale after re-indexing; that run was invalid and I added a check so it cannot happen silently.

### Answers (20 questions: 10 answerable, 10 must be refused), local model qwen2.5:7b
| Prompt | Passed | Notes |
|---|---|---|
| v1 (kept) | 18/20 | 8/10 answerable, 10/10 refused, median about 29 s per answer, no API cost |
| v2 (rejected) | 18/20 | 6 answers were cut off after an introduction, so the score hid a real fault |
| v3 (rejected) | 14/20 | answered "what is the CEO's home address", a safety regression |

Known failures: "stop a member from being charged again" (wording far from the article), and "How to import 300 members from Excel?" is refused because the article says CSV.

### Ingestion
- 1,559 of 1,560 sitemap articles saved; 1 returned 404 and was logged, not retried forever.
- Daily update ran from the Windows scheduler: 0 added, 0 updated, 0 removed, 0 new chunks embedded.

## Task 2: Inbox Agent

### Email classification (50 emails I wrote or edited)
| Method | Correct | Risky misses | Median time |
|---|---|---|---|
| Keyword rules | 19/50 | not counted | instant |
| qwen2.5:7b | 45/50 | 1 | 2.1 s |

On the first 20 emails (used while building) qwen2.5:7b scored 19/20. On the 30 it had not seen it scored 26/30.
qwen2.5:3b was tested on the first 20 only: 15/20, 2 risky misses, median 1.0 s. I chose 7b because it missed no risky emails there.
A risky miss means an email that needs a human was labelled as safe.

PENDING: draft quality, edit rate and the 20-in-a-row rule need real review sessions.

## Task 3: Meeting to Scope

Transcripts: three role-play style conversations (Meeting A 28 lines, B 26 lines, C 23 lines, C is the follow-up to A). They were drafted with AI assistance, not recorded with a friend.

### 29 checks on the three meetings (local model qwen2.5:7b)
Raw score 26/29. One pass is a false positive ("price filter removal reported" matched the quote of a wrong item), so the true score is 25/29. I wrote the checks after seeing early outputs, so this is not a blind test.

Failures:
- Price range filter ("maybe") was not extracted from Meeting A, so a later removal of it could not be detected.
- The online booking request was reported twice in the change report.
- The city filter was wrongly reported as removed, although the client said "City is enough".

Human review caught the wrong removal before approval. The system's own output was not trusted.

### Prompt versions for the transcript analyst
| Version | Result |
|---|---|
| v1 | 14 items, invented "March 2023", listed facts and asides (600 vendors, testing, budget) as requirements, nothing marked confirmed |
| v2 | 8 items, no invented year, 4 confirmed, but deadline and budget were dropped |
| v2.1 | deadline and budget lines are now extracted by plain text matching, quotes are checked sentence by sentence |

### Estimates
Meeting A first draft: 137 hours for a client who wanted to spend little, with invented criteria such as button sizes and SEO. I then capped tasks and criteria in the prompt. Estimates are model guesses with no human reference estimate, so they are not validated.

### Other findings
- Approval is enforced: sending an unapproved or edited proposal prints BLOCKED.
- Meeting B (a candle shop) does not match the directory product, so its feasibility results are weak. A claim that UPI payments are an existing setting needs checking against its source.

## Claude comparison
PENDING: no Claude API key was available when these tests were run.

## Limitations
- Local models are used instead of Claude so far.
- Only about 30 screenshots are described.
- Emails E21 to E50 were drafted with AI assistance (to be rewritten by me).


### Meeting B review
The model drafted the shipping email for the client instead of the customer, invented a card form with CVV fields, and called the payment item an existing setting before the client had chosen a provider. A person caught all three before approval. The model draft is saved next to the corrected proposal.
