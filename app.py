"""MahBot AI - starter Facebook Messenger webhook.

This is a development template, not a hosted service. Configure Meta credentials
and an OpenAI-compatible model endpoint before deploying.
"""
import os
import logging
from typing import Optional

import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import PlainTextResponse

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("mahbot")
app = FastAPI(title="MahBot AI", version="0.1.0")

VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN", "change-this-token")
PAGE_ACCESS_TOKEN = os.getenv("META_PAGE_ACCESS_TOKEN", "")
GRAPH_VERSION = os.getenv("META_GRAPH_VERSION", "v23.0")
LLM_URL = os.getenv("LLM_BASE_URL", "")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "المتجر")
BUSINESS_INFO = os.getenv("BUSINESS_INFO", "أضف هنا وصف المتجر والأسعار وسياسة التوصيل.")

SYSTEM_PROMPT = f"""أنت مساعد خدمة عملاء لمتجر اسمه {BUSINESS_NAME}.
أجب باللغة العربية الليبية الودودة وباختصار. اعتمد فقط على معلومات المتجر التالية:
{BUSINESS_INFO}
لا تخترع أسعاراً أو مخزوناً أو مواعيد توصيل. إذا لم تعرف الإجابة، اطلب من الزبون الانتظار وسيتم تحويله لموظف.
لا تطلب بيانات بطاقة مصرفية أو كلمات مرور أو رموز تحقق. اطلب أقل قدر لازم من بيانات الطلب.
"""

async def ask_ai(message: str) -> str:
    """Call an OpenAI-compatible chat-completions endpoint."""
    if not LLM_URL or not LLM_MODEL:
        return "أهلاً بيك 👋 نقدر نساعدك في استفسارك. شن المنتج أو الخدمة اللي تبي تعرف عليها؟"
    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
        "temperature": 0.4,
        "max_tokens": 300,
    }
    async with httpx.AsyncClient(timeout=25) as client:
        response = await client.post(LLM_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
    return data["choices"][0]["message"]["content"].strip()

async def send_message(recipient_id: str, text: str) -> None:
    if not PAGE_ACCESS_TOKEN:
        log.warning("No PAGE_ACCESS_TOKEN configured; reply not sent")
        return
    url = f"https://graph.facebook.com/{GRAPH_VERSION}/me/messages"
    payload = {"recipient": {"id": recipient_id}, "message": {"text": text}}
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(url, params={"access_token": PAGE_ACCESS_TOKEN}, json=payload)
        if response.is_error:
            log.error("Meta send failed: %s", response.text[:500])
            response.raise_for_status()

@app.get("/webhook", response_class=PlainTextResponse)
async def verify_webhook(request: Request):
    q = request.query_params
    if q.get("hub.mode") == "subscribe" and q.get("hub.verify_token") == VERIFY_TOKEN:
        return q.get("hub.challenge", "")
    raise HTTPException(status_code=403, detail="Verification failed")

@app.post("/webhook")
async def receive_webhook(request: Request):
    body = await request.json()
    if body.get("object") != "page":
        return {"status": "ignored"}
    for entry in body.get("entry", []):
        for event in entry.get("messaging", []):
            if event.get("message", {}).get("is_echo"):
                continue
            sender = event.get("sender", {}).get("id")
            message = event.get("message", {}).get("text")
            if sender and message:
                try:
                    reply = await ask_ai(message)
                    await send_message(sender, reply[:1900])
                except Exception:
                    log.exception("Failed handling Messenger event")
                    # Avoid sending technical details to customers.
                    try:
                        await send_message(sender, "سامحنا، صار خلل بسيط. بنحوّلوك لموظف يساعدك.")
                    except Exception:
                        log.exception("Fallback reply failed")
    return {"status": "ok"}

@app.get("/health")
async def health():
    return {"status": "ok", "configured": bool(PAGE_ACCESS_TOKEN and LLM_URL and LLM_MODEL)}
