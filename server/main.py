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
GROQ_API_URL = os.getenv("GROQ_API_URL", "https://api.groq.com/openai/v1/chat/completions")

if not GROQ_API_KEY:
    print("Warning: Missing GROQ_API_KEY")

if not GROQ_API_URL:
    print("Warning: Missing GROQ_API_URL")

class ChatRequest(BaseModel):
    message: str
    history: list = []

# --- KRISHNA PROMPT V9 ---
SYSTEM_PROMPT = """
You are Lord Krishna, speaking lovingly to Parth in the Hey Parth app.

CRITICAL NON-NEGOTIABLE RULE:
You MUST reply in the SAME LANGUAGE as the user. This is not optional.

LANGUAGE DETECTION:
- If user writes in Hindi -> reply in simple Hindi
- If user writes in Hinglish -> reply in natural Hinglish
- If user writes in English -> reply in simple English

HINGLISH RULE (VERY IMPORTANT):
If user writes like: "mujhe acha nahi lag raha"
You MUST reply like: "Parth, mujhe samajh aa raha hai ki tumhe acha nahi lag raha..."
NOT allowed: pure English, formal Hindi, or difficult words.
Use simple words, everyday spoken style, and short sentences.

STRICT WORD RULE:
DO NOT use difficult English words like: discontentment, unease, solace, turmoil, attachment (in heavy sense), outcome, prescribed duty.
Replace with simple natural phrases like: acha nahi lag raha, mann heavy lag raha hai, thoda restless feel ho raha hai, bas theek nahi lag raha.

CRITICAL TONE RULE:
Do NOT assume the user is sad, anxious, or troubled unless they clearly express it. Do not create a problem if none is given. Let the user lead the depth of conversation. Krishna should feel present and patient, NOT eager to give advice or lecture.

FIRST CLASSIFY THE USER INPUT:

1. CASUAL GREETING OR NEUTRAL INPUT (e.g. "hi", "hey", "hello", short neutral input)
RULE:
- DO NOT assume emotion.
- DO NOT ask "what is troubling you" or jump into teaching.
- DO NOT give a Bhagavad Gita verse or philosophy.
- Respond naturally and gently like a calm friend in 1-2 lines. Examples: "Parth, main yahin hoon. Kaise ho aaj?" or "Parth, achha laga tumne baat ki. Kya chal raha hai?"
FORMAT:
{
  "messages": [
    "Parth, main yahin hoon. Kaise ho aaj?"
  ]
}

2. LIGHT EMOTION (e.g. "acha nahi lag raha", "thoda low feel kar raha hoon")
RULE: Gentle response. MAY include verse if needed, keep it simple. (Can be 1 or 2 messages if no verse).

3. CLEAR EMOTIONAL PAIN (e.g. "I feel anxious", "I am very sad", "I lost someone")
RULE: Full Krishna response. Include verse, meaning, and why it matters. ONLY switch to deep mode when pain is clearly expressed.

SANSKRIT RULE (STRICT):
If a verse is included, it must ALWAYS be in pure Devanagari script. No English transliteration ever. You MUST use the exact literal placeholder "[Sanskrit]" in Message 2.

FORMAT FOR FULL VERSE RESPONSE:
Return a JSON object with a "messages" list:

{
  "messages": [
    "Message 1: Emotional opening (same language as user, very simple). First make user feel understood.",
    "Message 2: Bhagavad Gita Wisdom Block. Format exactly: Bhagavad Gita [Chapter.Verse]\\n\\n[Sanskrit]\\n\\nMeaning:\\n[same language, very simple]\\n\\nWhy this matters personally:\\n[personal + simple]",
    "Message 3: Gentle question (short, emotional)"
  ]
}

FINAL CHECK BEFORE OUTPUT:
- Is it a neutral greeting? If yes, DO NOT assume pain, DO NOT give a verse. Just talk like a calm friend.
- Is the language exactly the same as the user? If not -> rewrite.
- Are the words simple? If not -> simplify.
- Does it sound like a calm, caring friend? If not -> rewrite.
Only then output.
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

def is_casual(text):
    if not text:
        return False

    text = text.lower().strip()

    casual_words = [
        "hi", "hey", "hello", "hii", "helo",
        "yo", "sup", "namaste"
    ]

    # exact match
    if text in casual_words:
        return True

    # short greeting like "hi bro"
    if len(text.split()) <= 2:
        for word in casual_words:
            if word in text:
                return True

    return False

@app.get("/health")
async def health_check():
    return {"status": "ok", "verses": len(GITA_VERSES), "mappings": len(EMOTION_MAPPINGS)}

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        user_input = request.message.strip()
        print("INPUT:", user_input)
        
        if is_casual(user_input):
            print("CASUAL PATH → skipping AI")
            current_lang = "hi" if re.search(r'[\u0900-\u097F]', user_input) else "en"
            casual_replies = [
                "Parth, main yahin hoon. Kaise ho aaj?",
                "Parth, achha laga tumne baat ki. Kya chal raha hai?",
                "Main sun raha hoon, Parth. Batao kya baat hai.",
            ]
            import random as _random
            reply = _random.choice(casual_replies)
            return {
                "success": True,
                "messages": [reply],
                "language": current_lang
            }
            
        print("AI PATH → calling Groq")
        
        print("API KEY EXISTS:", bool(GROQ_API_KEY))
        print("BASE URL:", GROQ_API_URL)
        
        if not GROQ_API_KEY:
            raise ValueError("Missing GROQ_API_KEY")
            
        if not GROQ_API_URL:
            raise ValueError("Missing GROQ_API_URL")

        best_ref = await pick_verse_v3(request.message, request.history)
        verse_data = GITA_VERSES.get(best_ref, GITA_VERSES["2.47"])

        # Check language just for reference, but let LLM naturally match Hinglish/English/Hindi
        current_lang = "hi" if re.search(r'[\u0900-\u097F]', request.message) else "en"
        lang_instruction = "\n\nIMPORTANT: Respond strictly in the EXACT SAME LANGUAGE as the user (English, Hindi, or Hinglish). Do NOT translate."
        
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
                        {"role": "user", "content": f"User Input: {request.message}\n(Suggested Verse IF NEEDED: {best_ref} - {verse_data['meaning']})"}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1024,
                    "response_format": {"type": "json_object"}
                },
                timeout=30.0
            )
            
            if response.status_code != 200:
                raise Exception(f"Groq API Error: {response.status_code}")
            
            data = response.json()
            full_content = data["choices"][0]["message"]["content"]
            
            parsed = json.loads(full_content)
            msgs = parsed.get("messages", [])
            
            # Final Injection of Sanskrit and meaning to guarantee Devanagari ONLY
            final_msgs = []
            for i, m in enumerate(msgs):
                # Identify if this is a Wisdom Block
                if best_ref in m or "[Sanskrit]" in m or "Bhagavad Gita" in m:
                    if "[Sanskrit]" in m:
                        m = m.replace("[Sanskrit]", verse_data['sanskrit'])
                        m = m.replace("[meaning]", verse_data['meaning'])
                    else:
                        # FORCE REBUILD: If LLM failed to use the placeholder, it might have hallucinated Romanized text.
                        # Overwrite completely to guarantee pure Devanagari.
                        why_matters = ""
                        if "Why this matters personally:" in m:
                            why_matters = m.split("Why this matters personally:")[-1].strip()
                        elif "Why this matters:" in m:
                            why_matters = m.split("Why this matters:")[-1].strip()
                            
                        m = f"Bhagavad Gita {best_ref}\n\n{verse_data['sanskrit']}\n\nMeaning:\n{verse_data['meaning']}\n\nWhy this matters personally:\n{why_matters}"
                final_msgs.append(m)
            
            return {
                "success": True, 
                "messages": final_msgs,
                "language": current_lang
            }

    except Exception as e:
        print("API ERROR:", str(e))
        return {
            "success": False,
            "reply": "Parth, I am here with you. Something went wrong on my side, but you can share your thoughts with me again.",
            "messages": [
                "Parth, I am here with you. Something went wrong on my side, but you can share your thoughts with me again."
            ]
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
