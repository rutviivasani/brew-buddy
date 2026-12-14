# improved_v2.py: BM25 + synonyms + safety rule only for medical questions
# + skip the LLM for order-status questions (fixed hand-over message, no API call)
import time, json
from llm import call_llm
from improved import DOCS, BM25, tokenize, SYSTEM_PROMPT

SYNONYMS = {
    "kitne": "how long", "din": "days", "chalega": "last", "chalta": "last",
    "kaise": "how", "banani": "make", "banana": "make", "paani": "water",
    "leaked": "damaged leaking replacement refund photo",
    "leak": "damaged leaking replacement refund photo",
    "leaking": "damaged leaking replacement refund photo",
    "damaged": "damaged replacement refund photo",
    "broken": "damaged replacement refund photo",
}
SAFETY = [d for d in DOCS if d.startswith("id: kb-003")][0]

MEDICAL = ["pregnan", "heart", "condition", "medical", "doctor", "medicine",
           "medication", "diabetes", "blood pressure", "disease", "allerg",
           "breastfeed", "sick", "health"]

def is_medical(q):
    q = q.lower()
    return any(w in q for w in MEDICAL)

# Skip-the-LLM: order-status questions get a fixed reply, no API call.
# Phrases are specific on purpose, so "Can I cancel my order?" still goes to the KB.
ORDER_STATUS = ["hasn't arrived", "hasnt arrived", "not arrived", "not delivered",
                "hasn't been delivered", "where is my order", "where's my order",
                "order status", "track my order", "tracking", "when will my order",
                "order is late", "order hasn't"]
HANDOVER = ("I'm sorry your order hasn't arrived. Could you please share your order number? "
            "I'm handing this over to our support team, who will check it for you.")

def is_order_status(q):
    q = q.lower()
    return any(p in q for p in ORDER_STATUS)

def expand(q):
    extra = [SYNONYMS[t] for t in tokenize(q) if t in SYNONYMS]
    return q + " " + " ".join(extra)

def retrieve2(question, k=3):
    scores = BM25.get_scores(tokenize(expand(question)))
    top = sorted(range(len(DOCS)), key=lambda i: scores[i], reverse=True)[:k]
    chunks = [DOCS[i] for i in top if DOCS[i] != SAFETY]
    if is_medical(question):
        return [SAFETY] + chunks[:k]
    return chunks[:k]

def answer(question):
    start = time.time()
    if is_order_status(question):   # no LLM call: 0 tokens, 0 cost
        return {"question": question, "answer": HANDOVER, "retrieved": ["SKIPPED-LLM"],
                "input_tokens": 0, "output_tokens": 0,
                "latency_s": round(time.time() - start, 2)}
    chunks = retrieve2(question)
    text, tok_in, tok_out = call_llm(SYSTEM_PROMPT.format(kb="\n".join(chunks)), question)
    return {"question": question, "answer": text,
            "retrieved": [c.split("\n")[0] for c in chunks],
            "input_tokens": tok_in, "output_tokens": tok_out,
            "latency_s": round(time.time() - start, 2)}

if __name__ == "__main__":
    import sys
    questions = [q.strip() for q in open("eval/questions.txt", encoding="utf-8") if q.strip()]
    if len(sys.argv) > 1 and sys.argv[1] == "check":   # free: no API calls
        for q in questions:
            tag = "SKIP LLM (order status)" if is_order_status(q) else [c.split("\n")[0] for c in retrieve2(q)]
            print(q, "->", tag)
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "patch":   # free: re-uses saved results, only swaps skipped questions
        res = json.load(open("results_mine2.json", encoding="utf-8"))
        for i, r in enumerate(res):
            if is_order_status(r["question"]):
                res[i] = answer(r["question"])
                print("patched:", r["question"])
        json.dump(res, open("results_mine2.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        sys.exit()
    results = []
    for q in questions:
        r = answer(q)
        print(r["question"], "->", r["input_tokens"], "tokens in", r["retrieved"])
        results.append(r)
        time.sleep(4)
    json.dump(results, open("results_mine2.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("done:", len(results), "questions")