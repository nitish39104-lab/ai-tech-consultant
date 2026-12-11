import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import {
  loadLog, makeDraft, mayAutoSend, record, streak, VERSION, type Draft, type Feedback,
} from "./agent.js";

const emails = JSON.parse(await readFile("emails.json", "utf8")) as
  { id: string; body: string }[];
const drafts = new Map<string, Draft>();
const handled = new Set<string>();

const escape = (text: string): string =>
  text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");

const page = (content: string): string =>
  `<!doctype html><meta charset="utf-8"><title>Inbox Agent</title>
<body style="font-family:sans-serif;max-width:720px;margin:40px auto">
<h1>Inbox Agent</h1>${content}`;

function entry(id: string, draft: Draft, sent: string, outcome: Feedback["outcome"]): Feedback {
  return { emailId: id, kind: draft.kind, draft: draft.text, sent, outcome,
    sources: draft.sources, draftVersion: VERSION, at: new Date().toISOString() };
}

async function nextPage(): Promise<string> {
  for (const email of emails) {
    const log = await loadLog();
    if (handled.has(email.id) || log.some((f) => f.emailId === email.id)) continue;
    const draft = drafts.get(email.id) ?? await makeDraft(email.body, log);
    drafts.set(email.id, draft);
    if (mayAutoSend(log, draft)) {
      handled.add(email.id);
      await record(entry(email.id, draft, draft.text, "auto"));
      continue;
    }
    const sources = draft.sources
      .map((url) => `<li><a href="${escape(url)}">${escape(url)}</a></li>`).join("");
    return page(`<p><b>${email.id}</b> | ${draft.kind} | unchanged in a row:
${streak(log, draft.kind)}/20</p><blockquote>${escape(email.body)}</blockquote>
<form method="post"><input type="hidden" name="id" value="${email.id}">
<textarea name="text" rows="12" style="width:100%">${escape(draft.text)}</textarea>
<p><button name="action" value="send">Send (simulated)</button>
<button name="action" value="reject">Reject</button></p></form>
<h3>Sources</h3><ul>${sources || "<li>None. A person must write the facts.</li>"}</ul>`);
  }
  return page("<p>Inbox is empty.</p>");
}

createServer(async (request, response) => {
  try {
    if (request.url !== "/") {
      response.writeHead(404).end();
      return;
    }
    if (request.method === "POST") {
      let body = "";
      for await (const chunk of request) body += chunk;
      const form = new URLSearchParams(body);
      const id = form.get("id") ?? "";
      const draft = drafts.get(id);
      const log = await loadLog();
      if (draft && !handled.has(id) && !log.some((f) => f.emailId === id)) {
        handled.add(id);
        const sent = (form.get("text") ?? "").replace(/\r\n/g, "\n").trim();
        const rejected = form.get("action") === "reject";
        const outcome = rejected ? "rejected"
          : sent === draft.text.trim() ? "unchanged" : "edited";
        await record(entry(id, draft, rejected ? "" : sent, outcome));
      }
      response.writeHead(303, { Location: "/" }).end();
      return;
    }
    const html = await nextPage();
    response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }).end(html);
  } catch (error) {
    console.error(error);
    response.writeHead(503, { "Content-Type": "text/html; charset=utf-8" })
      .end(page("<p>Knowledge service or model unavailable. No draft was created.</p>"));
  }
}).listen(3000, "127.0.0.1", () => console.log("Open http://127.0.0.1:3000"));
