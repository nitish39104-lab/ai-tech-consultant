from eval_search import CASES  # this also prints the keyword results
from hybrid import hybrid_search

passed = 0
for question, expected in CASES:
    urls = [url for _, url, _ in hybrid_search(question)]
    ok = any(f"/articles/{i}-" in url for url in urls for i in expected)
    passed += ok
    print("PASS" if ok else "FAIL", question)

print(f"\nHybrid, right article in top 6: {passed}/{len(CASES)}")