export interface Source {
  title: string;
  url: string;
  text: string;
}

const API = process.env.KNOWLEDGE_API ?? "http://127.0.0.1:8000";

export async function searchKnowledge(question: string): Promise<Source[]> {
  const response = await fetch(`${API}/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: question.slice(0, 2000) }),
    signal: AbortSignal.timeout(15_000),
  });
  if (!response.ok) {
    throw new Error(`Knowledge API returned ${response.status}`);
  }
  return (await response.json()) as Source[];
}