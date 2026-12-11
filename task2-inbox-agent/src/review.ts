import { appendFile, mkdir, readFile } from "node:fs/promises";
import { createInterface } from "node:readline/promises";
import { classify, needsHuman, type Kind } from "./classify.js";
import { searchKnowledge, type Source } from "./knowledge.js";

interface Email { id: string; body: string; }
interface Feedback {
  emailId: string; kind: Kind; draft: string; sent: string;
  outcome: "unchanged" | "edited" | "rejected";
  sources: string[]; draftVersion: string; at: string;
}

const LOG = "data/feedback.jsonl";

async function loadLog(): Promise<Feedback[]> {
  const text = await readFile(LOG, "utf8").catch(() => "");
  return text.split("\n").filter(Boolean).map((line) => JSON.parse(line) as Feedback);
}

function streak(log: Feedback[], kind: Kind): number {
  const same = log.filter((f) => f.kind === kind).reverse();
  const broken = same.findIndex((f) => f.outcome !== "unchanged");
  return broken === -1 ? same.length : broken;
}

function makeDraft(kind: Kind, source: Source | undefined): string {
  if (needsHuman(kind) || !source) {
    return "Hi, thanks for writing. A team member will review this and reply.";
  }
  return `Hi, thanks for writing. This guide may help: ${source.title} ${source.url}`;
}

await mkdir("data", { recursive: true });
const emails = JSON.parse(await readFile("emails.json", "utf8")) as Email[];
const log = await loadLog();
const terminal = createInterface({ input: process.stdin, output: process.stdout });

for (const email of emails) {
  if (log.some((f) => f.emailId === email.id)) continue; // never send twice

  const kind = classify(email.body);
  const sources = await searchKnowledge(email.body);
  const draft = makeDraft(kind, sources[0]);
  console.log(`\n${email.id} [${kind}] ${email.body}\n\nDRAFT: ${draft}`);

  const choice = await terminal.question("(s)end, (e)dit, (r)eject, (q)uit: ");
  if (choice === "q") break;
  if (!["s", "e", "r"].includes(choice)) continue;

  const sent = choice === "s" ? draft
    : choice === "e" ? await terminal.question("Your reply: ") : "";
  const outcome = choice === "r" ? "rejected" : sent === draft ? "unchanged" : "edited";
  const record: Feedback = {
    emailId: email.id, kind, draft, sent, outcome,
    sources: sources.map((s) => s.url), draftVersion: "template-v1",
    at: new Date().toISOString(),
  };
  log.push(record);
  await appendFile(LOG, JSON.stringify(record) + "\n");
  console.log(`Unchanged in a row for ${kind}: ${streak(log, kind)}/20`);
}
terminal.close();