export type Kind =
  | "how_to" | "troubleshooting" | "refund" | "complaint"
  | "quote" | "project" | "follow_up";

// Order matters: risky kinds are checked first
const RULES: [Kind, RegExp][] = [
  ["refund", /refund|charged|money back|cancel my/i],
  ["complaint", /unacceptable|disappointed|angry|worst|frustrat/i],
  ["quote", /how much|quote|price|cost/i],
  ["follow_up", /following up|any update|last week|my previous/i],
  ["project", /can you (build|add|create)|new feature|custom/i],
  ["troubleshooting", /not working|error|broken|fail|can't|cannot/i],
];

export function classify(body: string): Kind {
  return RULES.find(([, pattern]) => pattern.test(body))?.[0] ?? "how_to";
}

export function needsHuman(kind: Kind): boolean {
  return ["refund", "complaint", "quote", "project"].includes(kind);
}