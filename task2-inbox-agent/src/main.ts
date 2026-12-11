import { searchKnowledge } from "./knowledge.js";

const email = "Hi, one of my members wants to stop paying. How do I cancel it?";

try {
  const sources = await searchKnowledge(email);
  for (const source of sources.slice(0, 3)) {
    console.log(`${source.title}\n${source.url}\n`);
  }
} catch (error) {
  console.error("Knowledge service unavailable. No draft created.", error);
  process.exitCode = 1;
}
