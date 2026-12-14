# compare.py: numbers table + a review file for hand-scoring
import json

# TODO: fill from https://ai.google.dev/pricing for YOUR model (USD per 1 million tokens)
PRICE_IN = 0.75
PRICE_OUT = 3.75
USD_TO_INR = 95

def load(path):
    return json.load(open(path, encoding="utf-8"))

def stats(results):
    n = len(results)
    avg_in = sum(r["input_tokens"] for r in results) / n
    avg_out = sum(r["output_tokens"] for r in results) / n
    avg_lat = sum(r["latency_s"] for r in results) / n
    cost_usd = (avg_in * PRICE_IN + avg_out * PRICE_OUT) / 1_000_000 * 1000
    return avg_in, avg_out, cost_usd * USD_TO_INR, avg_lat

base, mine = load("results_baseline.json"), load("results_mine.json")
print("Version | Avg in | Avg out | Cost per 1000 q (Rs) | Latency (s)")
for name, res in [("Baseline", base), ("Mine", mine)]:
    a, b, c, d = stats(res)
    print(f"{name} | {a:.0f} | {b:.0f} | {c:.2f} | {d:.2f}")

expected = [l.strip() for l in open("eval/expected.md", encoding="utf-8") if l.strip()]
with open("review.md", "w", encoding="utf-8") as f:
    for i, (b, m) in enumerate(zip(base, mine)):
        f.write(f"## {b['question']}\n")
        f.write(f"**Expected:** {expected[i]}\n\n")
        f.write(f"**Baseline:** {b['answer']}\n\n")
        f.write(f"**Mine:** {m['answer']}\n")
        f.write(f"(retrieved: {m['retrieved']})\n\n")
        f.write("Baseline: GOOD / BAD    Mine: GOOD / BAD\n\n---\n\n")
print("wrote review.md")