# improved.py: our version. Sends only the 3 most relevant KB entries.
import glob, time, json, re
from rank_bm25 import BM25Okapi
from llm import call_llm

SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you are not sure and offer to connect the customer to the support team.
Never give medical advice.

KNOWLEDGE BASE:
{kb}
"""

def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())

DOCS = [open(p, encoding="utf-8").read() for p in sorted(glob.glob("kb/*"))]
BM25 = BM25Okapi([tokenize(d) for d in DOCS])

def retrieve(question, k=3):
    scores = BM25.get_scores(tokenize(question))
    top = sorted(range(len(DOCS)), key=lambda i: scores[i], reverse=True)[:k]
    return [DOCS[i] for i in top]

def answer(question):
    start = time.time()
    chunks = retrieve(question)
    kb = "\n".join(chunks)
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb=kb), question)
    ids = [c.split("\n")[0] for c in chunks]
    return {"question": question, "answer": text, "retrieved": ids,
            "input_tokens": tok_in, "output_tokens": tok_out,
            "latency_s": round(time.time() - start, 2)}

if __name__ == "__main__":
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    results = []
    for q in questions:
        r = answer(q)
        print(r["question"], "->", r["input_tokens"], "tokens in", r["retrieved"])
        results.append(r)
        time.sleep(4)
    json.dump(results, open("results_mine.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")