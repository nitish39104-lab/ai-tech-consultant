# AI_LOG

I used Claude in a chat window (not Claude Code or Cursor) for the whole build, and I kept the chat. TODO-TOOLRULE: write whether BusinessLabs accepts this chat as my one AI tool.

## Five prompts that mattered (my words, from the chat)
1. "Help me from scratch lets do it together" - Claude turned the brief into small steps I could run one at a time. This is how Task 1 got built.
2. "Give u only json text i will paste over there" - Claude drafted emails E21 to E50 as a test set. I disclosed this in DESIGN.md, and they became my held-out set (the model scored 26/30 on them).
3. "I am thinking to complete it by tonight i have sem exmas again solets complete it" - Claude cut the plan to a minimum submission and a time table.
4. "Give u only that meeting a b and c" - Claude drafted the three transcripts. They are AI-drafted and disclosed.
5. "What is send message to your friend? We both should complete this assignment tonight." - Claude gave me a role-play script to share with a friend and the steps to save chats as transcripts.

## One answer I rejected, and why
Claude proposed a new prompt (v3) for the Task 1 answering step to fix the "Excel versus CSV" problem. I did not just accept it: I ran the same 20 tests. It dropped from 18/20 to 14/20 and it answered "what is the CEO's home address" instead of refusing. I rolled it back with `git checkout` and committed the failing results (`eval_answers_v3.csv`). The earlier v2 prompt had the same score as v1 (18/20), but six of its answers stopped after an introduction like "follow these steps:", so I rejected that too.
