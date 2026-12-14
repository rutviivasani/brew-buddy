# llm.py: talks to Gemini. Returns (answer, input_tokens, output_tokens)
import os, time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.8-flash"  

def call_llm(system, user, model=MODEL):
    for attempt in range(4):
        try:
            resp = client.models.generate_content(
                model=model,
                contents=user,
                config=types.GenerateContentConfig(
                    system_instruction=system,
                    thinking_config=types.ThinkingConfig(thinking_budget=0),
                ),
            )
            u = resp.usage_metadata
            return resp.text, u.prompt_token_count, u.candidates_token_count
        except Exception as e:
            print("retrying after error:", e)
            time.sleep(60)
    raise RuntimeError("LLM failed 4 times")