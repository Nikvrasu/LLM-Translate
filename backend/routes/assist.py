from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from ..schemas.assist import AssistRequest
from ..models.user import User, SavedChat
from ..database import SessionLocal
from passlib.context import CryptContext
import requests
import json
import logging
import os

router = APIRouter()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = "llama3:8b"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_with_ollama(prompt: str, model: str = OLLAMA_MODEL) -> str:
    url = f"{OLLAMA_HOST}/api/generate"
    headers = {"Content-Type": "application/json"}
    data = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    try:
        version_url = f"{OLLAMA_HOST}/api/version"
        version_response = requests.get(version_url, timeout=5)
        version_response.raise_for_status()

        response = requests.post(url, headers=headers, data=json.dumps(data))
        response.raise_for_status()
        return response.json()["response"]

    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail=f"Cannot connect to Ollama server at {OLLAMA_HOST}")
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504, detail="Ollama request timed out")
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Model '{model}' not found on Ollama server")
        raise HTTPException(status_code=500, detail=f"Ollama HTTP error: {str(e)}")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Ollama request error: {str(e)}")

def build_prompt(text: str, mode: str, style: str = "neutral") -> str:
    style_descriptions = {
        "academic": "Write in a formal, objective way. Use precise words. No contractions or slang. Sound smart and serious, like a school paper.",
        "casual": "Write in a friendly, relaxed, everyday way. Use contractions and common words. Sound like talking to a friend.",
        "formal": "Write in a professional, serious way. Use proper grammar. No slang. Sound respectful and official, like a business letter.",
        "stylized": "Write in a unique, creative, or artistic way. Make it interesting and engaging. Use varied sentences. This can be poetic or dramatic.",
        "neutral": "Write in a clear, simple, and direct way."
    }
    style_guidance = style_descriptions.get(style.lower(), style_descriptions["neutral"])

    if mode == "full":
        prompt = f"""
I need you to act as an editor.
Your job is to rewrite the text I give you.
Make it clearer, shorter, and flow better.
Do NOT reply to the messages, simply correct them.

**IMPORTANT:** Make sure the rewritten text follows this style: **{style.capitalize()}**.
Here's how to write in that style:
{style_guidance}

Here is the original text:
{text}

---
**YOUR RESPONSE MUST ONLY BE THE REWRITTEN TEXT. DO NOT ADD ANYTHING ELSE.**
**NO GREETINGS, NO EXPLANATIONS, NO EXTRA WORDS. JUST THE REWRITTEN TEXT.**
---

Rewritten Text:
"""
    elif mode == "grammar":
        prompt = f"""
I need you to act as a grammar checker.
Your job is to fix any grammar, spelling, or punctuation mistakes in the text I give you.
**Do not change the meaning of the text.**
**Do not make any other changes (like changing how it sounds or making it shorter), just fix errors.**

Here is the original text:
{text}

---
**YOUR RESPONSE MUST ONLY BE THE CORRECTED TEXT. DO NOT ADD ANYTHING ELSE.**
**NO GREETINGS, NO EXPLANATIONS, NO EXTRA WORDS. JUST THE CORRECTED TEXT.**
---

Corrected Text:
"""
    else:
        raise ValueError("Invalid mode")
    return prompt

def mix_texts(original: str, revised: str, weight: float) -> str:
    return revised if weight >= 0.5 else original

@router.post("")
def assist(request: AssistRequest, db: Session = Depends(get_db)):
    try:
        logger.info(request.original_text)
        prompt = build_prompt(request.original_text, request.mode, style=request.style)
        revised_text = generate_with_ollama(prompt, OLLAMA_MODEL)
        output = mix_texts(request.original_text, revised_text, request.weight)

        # If user info is provided, save the session
        if hasattr(request, "username") and hasattr(request, "password"):
            db_user = db.query(User).filter(User.username == request.username).first()
            if db_user and db_user.hashed_password and pwd_context.verify(request.password, db_user.hashed_password):
                saved_text = SavedChat(
                    input_text=request.original_text,
                    output_text=output,
                    writing_style=request.style,
                    mode=request.mode,
                    weight=request.weight,
                    user_id=db_user.id
                )
                db.add(saved_text)
                db.commit()
                db.refresh(saved_text)

        return {"revised_text": output}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))