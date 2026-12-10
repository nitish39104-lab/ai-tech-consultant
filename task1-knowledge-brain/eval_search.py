from ask import search

# (question, article IDs that count as correct)
CASES = [
    ("can I send a mass email campaign", ["5000558357"]),
    ("how do I create a mailbox for my website", ["5000558363"]),
    ("can I forward emails to another address", ["5000558373"]),
    ("where do I add my facebook link", ["5000558389"]),
    ("upload categories using a spreadsheet", ["5000558401"]),
    ("how to import members from CSV", ["5000558475"]),
    ("change the default styling of my site", ["5000559709"]),
    ("open webmail from admin", ["5000559800"]),
    ("stop a member from being charged again", ["5000567728", "5000674165"]),
    ("which fields are required when importing members", ["5000568062"]),
]

passed = 0
for question, expected in CASES:
    urls = [url for _, url, _ in search(question)]
    ok = any(f"/articles/{i}-" in url for url in urls for i in expected)
    passed += ok
    print("PASS" if ok else "FAIL", question)

print(f"\nRight article in top 6: {passed}/{len(CASES)}")