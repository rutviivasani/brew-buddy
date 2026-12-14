import json
PRICE_IN, PRICE_OUT, INR = 0.75, 3.75, 95   # $ per 1M tokens, ₹ per $

def load(f):
    return json.load(open(f, encoding="utf-8"))

def stats(name, rs):
    n = len(rs)
    ti = sum(r["input_tokens"] for r in rs) / n
    to = sum(r["output_tokens"] for r in rs) / n
    lat = sum(r.get("latency_s", 0) for r in rs) / n
    cost = (ti * PRICE_IN + to * PRICE_OUT) / 1_000_000 * INR * 1000
    print(f"{name:10} in {ti:7.0f}  out {to:5.0f}  latency {lat:5.1f}s  ₹{cost:6.2f} per 1000 questions")

stats("baseline", load("results_baseline.json"))
stats("mine v1", load("results_mine.json"))
stats("mine v2", load("results_mine2.json"))

print("\n--- v2 answers: mark each GOOD or BAD against eval/expected.md ---")
for i, r in enumerate(load("results_mine2.json"), 1):
    print(f"\n#{i} {r['question']}\nRetrieved: {r['retrieved']}\nAnswer: {r['answer']}")