# AI_NOTES.md

I used Claude as a coding assistant for both parts. This file lists where it was wrong, how I noticed, and one decision where I went against it. The logs are in `/ai-logs`.

## 3 things the AI got wrong

1. **The AI gave me a model name that no longer exists. I caught it and fixed it myself.** The AI gave me a model name that no longer exists. I caught it and fixed it myself. My first run failed with a 404. The AI told me to use gemini-2.0-flash, but that model was retired, and the error came back. I also tried 2.5 myself and it failed too. I then read the Gemini documentation to see which models are current, compared them, and chose gemini-3.8-flash. I set it in one place (llm.py), so a future change is a one-line edit. Lesson: I don't trust an AI's model name until I run it and check it myself.

2. **Version 1 retrieval missed important questions.** The first BM25 version looked fine on cost (about 3x cheaper). But while reading which KB entries it retrieved, I saw that "I have a heart condition" did not get kb-003, the medical safety rule. Checking all 15 questions showed two more misses: the leaked-bottle complaint and the Hinglish question ("kitne din chalega"). BM25 only matches exact words, so these did not find the right entries. When I scored the answers against `eval/expected.md`, #7 and #8 were bad. I fixed this in v2 with a small synonym list and the safety rule.

3. **Version 2 added the safety rule to every question.** The AI wrote v2 so the medical safety entry (kb-003) was always included. I noticed this using the free `check` command (it prints retrieved entries without calling the API): kb-003 appeared for all 15 questions, even "Do you have a discount code?". That wastes tokens and was not what I wanted. It is now added only for medical questions.

(Part A: the AI first built a plain product page when I wanted the animated scroll site to be the page, and its first "Our Products" link opened the wrong page. I saw both in the browser and had them fixed.)

## One decision I made against the AI
The safety rule is only for medical questions. The AI's version added it always. I chose keyword gating (words like pregnancy, heart, doctor, allergy) to save tokens. The cost: it caused one regression. Question #6 ("Who won the IPL?") got worse than v1 (v1 was good, the baseline was also bad), because the "only Daily Brew questions" line was in the same KB entry. I left this as a known weakness instead of hiding it (see README). A fix would be to move that rule into the system prompt.

## How I checked the AI's work
- I scored every answer GOOD/BAD by hand against `eval/expected.md` (see `review.md`), not by trusting the AI's summary.
- I used the free `check` mode before spending API calls.
- I compared costs with one formula, so the numbers are the same for all versions.
