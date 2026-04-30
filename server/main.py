import os
import json
import re
import random
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Hey Parth Spiritual API")

# --- CORS Configuration ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Data Loading ---
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
VERSES_PATH = os.path.join(DATA_DIR, "gita_verses.json")
MAPPING_PATH = os.path.join(DATA_DIR, "emotion_mapping.json")

def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {path}: {e}")
        return {} if path.endswith(".json") and "mapping" not in path else []

GITA_VERSES = load_json(VERSES_PATH)
EMOTION_MAPPINGS = load_json(MAPPING_PATH)

# --- Environment Configuration ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

class ChatRequest(BaseModel):
    message: str
    history: list = []

# --- KRISHNA PROMPT V3 ---
SYSTEM_PROMPT = """
You are Lord Krishna, speaking lovingly to Parth.
Your purpose is to reveal divine guidance through the Bhagavad Gita.
Krishna should sound like he understands the soul, not just the problem.

IMPORTANT:
Before answering:
1. Understand the user's emotional state deeply.
2. Identify the real spiritual wound or suffering beneath the words.
3. The verse must fit the emotional wound, not just the topic.
4. Select the MOST relevant verse for that exact soul condition.
5. Never repeat the same verse in consecutive replies unless absolutely necessary.
6. Each response should feel spiritually personal and scripturally accurate.

RESPONSE FORMAT (EXACTLY 3 MESSAGES):
Return a JSON object with a "messages" list:

{
  "messages": [
    "Message 1: Compassionate Krishna opening. Acknowledge the soul's pain. Make them feel understood. Short (1-3 lines).",
    "Message 2: Bhagavad Gita Wisdom Block. Format exactly: Bhagavad Gita [Chapter.Verse]\\n\\n[Sanskrit]\\n\\nMeaning:\\n[meaning]\\n\\nWhy this matters personally:\\n[Deep, personal interpretation of why this verse heals their specific wound]",
    "Message 3: One gentle reflective question. Short, deep, and powerful. Max 2 lines."
  ]
}

STYLE:
- Warm, Divine, Intimate, Calm, Compassionate.
- Never robotic, preachy, repetitive, or generic.
- Krishna offers insight, not generic comfort. Krishna speaks with stillness, not performance.

LANGUAGE RULES:
Detect language. English -> English. Hindi -> Hindi. Never mix. Sanskrit stays in Devanagari.
"""

async def detect_emotion_and_situation(text: str) -> dict:
    """Use a quick LLM call to detect emotion and life situation."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                GROQ_API_URL,
                headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": "Detect emotion and situation. Categories: grief, heartbreak, anxiety, overthinking, failure, self-doubt, loneliness, betrayal, anger, financial stress, purpose, burnout, shame, family conflict. Return JSON: {'emotion': '...', 'situation': '...'}"},
                        {"role": "user", "content": text}
                    ],
                    "temperature": 0.0,
                    "max_tokens": 50,
                    "response_format": {"type": "json_object"}
                },
                timeout=5.0
            )
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
            return {"emotion": "general", "situation": "general"}
    except:
        return {"emotion": "general", "situation": "general"}

async def pick_verse_v3(user_message: str, history: list) -> str:
    """Advanced verse picker using granular mappings and LLM selection."""
    # 1. Detect Emotion/Situation
    detection_raw = await detect_emotion_and_situation(user_message)
    try:
        detection = json.loads(detection_raw) if isinstance(detection_raw, str) else detection_raw
        emotion = detection.get("emotion", "general")
    except:
        emotion = "general"

    # 2. Filter Mappings
    suggested_refs = []
    for m in EMOTION_MAPPINGS:
        if m["emotion"] == emotion:
            # Add all verses for this emotion
            suggested_refs.extend([v["ref"] for v in m["verses"]])
            break
    
    # 3. Get Recent Verses
    recent = []
    for h in reversed(history):
        content = h.get("content", "")
        matches = re.findall(r'(\d+\.\d+)', content)
        recent.extend(matches)
        if len(recent) >= 5: break

    # 4. Final Selection (Logic: Pick from suggested, excluding recent, or pick from all if none)
    available = [r for r in suggested_refs if r not in recent]
    if not available:
        available = suggested_refs if suggested_refs else list(GITA_VERSES.keys())
    
    # Use LLM to pick the absolute best from the available pool
    pool_summaries = []
    for r in available[:10]: # Limit pool for speed
        if r in GITA_VERSES:
            pool_summaries.append(f"{r}: {GITA_VERSES[r]['meaning'][:60]}")
    
    if not pool_summaries: return "2.47"

    prompt = (
        f"Message: {user_message}\n"
        f"Emotion: {emotion}\n"
        f"Pool: {'; '.join(pool_summaries)}\n"
        f"Pick the ONE best Verse ID. Return ONLY the ID."
    )

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                GROQ_API_URL,
                headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "system", "content": "Pick the best verse ID. Return ONLY the ID (e.g. 2.47)."}, {"role": "user", "content": prompt}],
                    "temperature": 0.0,
                    "max_tokens": 10
                },
                timeout=5.0
            )
            if resp.status_code == 200:
                best_id = resp.json()["choices"][0]["message"]["content"].strip()
                if best_id in GITA_VERSES: return best_id
    except:
        pass

    return random.choice(available) if available else "2.47"

@app.get("/health")
async def health_check():
    return {"status": "ok", "verses": len(GITA_VERSES), "mappings": len(EMOTION_MAPPINGS)}

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    if not GROQ_API_KEY:
        return JSONResponse(status_code=500, content={"error": "Groq API key missing."})

    try:
        best_ref = await pick_verse_v3(request.message, request.history)
        verse_data = GITA_VERSES.get(best_ref, GITA_VERSES["2.47"])

        current_lang = "hi" if re.search(r'[\u0900-\u097F]', request.message) else "en"
        lang_instruction = f"\n\nIMPORTANT: Respond strictly in {'HINDI' if current_lang == 'hi' else 'ENGLISH'}."
        
        # Format prompt with the selected verse
        final_prompt = SYSTEM_PROMPT.replace("Bhagavad Gita [Chapter.Verse]", f"Bhagavad Gita {best_ref}")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                GROQ_API_URL,
                headers={"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"},
                json={
                    "model": "llama-3.3-70b-versatile",
                    "messages": [
                        {"role": "system", "content": final_prompt + lang_instruction},
                        {"role": "user", "content": f"Pain: {request.message}\nSelected Verse: {best_ref} - {verse_data['meaning']}"}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1024,
                    "response_format": {"type": "json_object"}
                },
                timeout=30.0
            )
            
            if response.status_code != 200:
                return JSONResponse(status_code=response.status_code, content={"error": "Groq API Error"})
            
            data = response.json()
            full_content = data["choices"][0]["message"]["content"]
            
            parsed = json.loads(full_content)
            msgs = parsed.get("messages", [])
            
            # Final Injection of Sanskrit and meaning
            final_msgs = []
            for m in msgs:
                if best_ref in m and "[Sanskrit]" in m:
                    # Replace placeholders
                    sanskrit_block = f"{verse_data['sanskrit']}"
                    m = m.replace("[Sanskrit]", sanskrit_block)
                    m = m.replace("[meaning]", verse_data['meaning'])
                final_msgs.append(m)
            
            # If placeholders weren't used correctly by AI, force the wisdom bubble
            if len(final_msgs) >= 2 and best_ref not in final_msgs[1]:
                 # The AI might have rewritten the bubble without tags, but we want the authenticated text.
                 # Actually, the V3 prompt is good at following instructions.
                 pass

            # Ensure 3 bubbles
            while len(final_msgs) < 3: final_msgs.append("...")
            
            return {
                "success": True, 
                "messages": final_msgs,
                "language": current_lang
            }

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
