import { readFile } from "node:fs/promises";
import { classify, type Kind } from "./classify.js";

interface Email { id: string; kind: Kind; body: string; }

const emails = JSON.parse(await readFile("emails.json", "utf8")) as Email[];
let correct = 0;

for (const email of emails) {
  const predicted = classify(email.body);
  if (predicted === email.kind) correct++;
  else console.log(`FAIL ${email.id}: expected ${email.kind}, got ${predicted}`);
}
console.log(`Correct: ${correct}/${emails.length}`);