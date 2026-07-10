import os
import requests
from fastapi import FastAPI, Form, Response, Request
from fastapi.responses import HTMLResponse
from src import config, database, legal_bot
from google import genai
from google.genai import types

app = FastAPI(title="NyayaBot Legal Assistant Server")

# Initialize database at startup
@app.on_event("startup")
def startup_event():
    print("Checking database status...")
    try:
        # Check if BNS JSON exists and initialize ChromaDB if empty
        database.get_collection()
        print("Database connection verified.")
    except Exception as e:
        print(f"Error connecting to database on startup: {e}")

@app.get("/", response_class=HTMLResponse)
def home():
    """Simple web UI home page for NyayaBot."""
    return """
    <html>
        <head>
            <title>NyayaBot Status</title>
            <style>
                body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #0f172a; color: #f1f5f9; padding: 40px; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 80vh; margin: 0; }
                .card { background-color: #1e293b; padding: 40px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4); text-align: center; border: 1px solid #334155; }
                h1 { color: #38bdf8; margin-bottom: 10px; }
                p { color: #94a3b8; font-size: 16px; margin-bottom: 20px; }
                .status-badge { background-color: #22c55e; color: #0f172a; padding: 6px 12px; border-radius: 20px; font-weight: bold; display: inline-block; }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>NyayaBot - Multi-Lingual Legal Assistant</h1>
                <p>The backend server is up and running smoothly.</p>
                <div class="status-badge">Active & Ready</div>
            </div>
        </body>
    </html>
    """

def transcribe_audio_with_gemini(audio_bytes: bytes, mime_type: str) -> str:
    """Uses Gemini to transcribe audio bytes in their native language."""
    print(f"Transcribing audio with MIME type: {mime_type}...")
    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)
    prompt = "Transcribe the following audio note exactly into its original spoken language text. Output ONLY the transcription, nothing else."

    try:
        response = legal_bot.client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[audio_part, prompt],
        )
        transcription = response.text.strip()
        print(f"Transcription result: {transcription}")
        return transcription
    except Exception as e:
        print(f"Transcription failed: {e}")
        return ""

@app.post("/webhook/whatsapp")
def whatsapp_webhook(
    Body: str = Form(None),
    From: str = Form(...),
    To: str = Form(...),
    NumMedia: int = Form(0),
    MediaUrl0: str = Form(None),
    MediaContentType0: str = Form(None)
):
    """
    Twilio WhatsApp Webhook endpoint. Handles incoming user text/voice messages,
    queries the vector database, formats the RAG prompt, gets the answer from Gemini,
    and returns a TwiML XML response.
    """
    user_query = Body or ""
    sender = From
    
    # 1. Handle Voice Note inputs
    if NumMedia > 0 and MediaUrl0 and MediaContentType0:
        if MediaContentType0.startswith("audio/"):
            print(f"Received audio message from {sender} via {MediaUrl0}")
            
            try:
                # Download audio file from Twilio
                # Note: Twilio requires Basic Auth (SID + Auth Token) to access media URLs in secure accounts
                auth = None
                if config.TWILIO_ACCOUNT_SID and config.TWILIO_AUTH_TOKEN:
                    auth = (config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)
                    
                audio_res = requests.get(MediaUrl0, auth=auth)
                if audio_res.status_code == 200:
                    audio_bytes = audio_res.content
                    
                    # Step A: Transcribe the audio using Gemini
                    transcribed_text = transcribe_audio_with_gemini(audio_bytes, MediaContentType0)
                    if transcribed_text:
                        user_query = transcribed_text
                    else:
                        user_query = "[Could not transcribe audio message]"
                else:
                    print(f"Failed to download audio from Twilio. Status: {audio_res.status_code}")
                    user_query = "[Failed to download audio message]"
            except Exception as e:
                print(f"Error downloading/transcribing audio: {e}")
                user_query = "[Error processing audio message]"

    # 2. Safety check: empty query
    if not user_query.strip() or user_query in ["[Could not transcribe audio message]", "[Failed to download audio message]", "[Error processing audio message]"]:
        reply = "Hello! I am NyayaBot, your BNS 2023 legal helper. I didn't receive a clear text or voice message. Please reply with a text message or a voice note describing your situation (e.g. 'Someone stole my phone' or 'My car was hit by a truck')."
    else:
        print(f"Processing query from {sender}: {user_query}")
        
        # 3. Retrieve relevant BNS sections (RAG Search)
        hits = []
        try:
            hits = database.search_laws(user_query, limit=3)
            print(f"Retrieved {len(hits)} matching legal sections.")
        except Exception as e:
            print(f"Database search failed: {e}")
            
        # 4. Generate response using Gemini
        reply = legal_bot.generate_legal_response(user_query, hits)
        print(f"Gemini reply (first 200 chars): {reply[:200]}")

    # 5. Format response in Twilio XML format (TwiML)
    # Twilio WhatsApp messages have a 1600 character limit — truncate if needed
    if len(reply) > 1500:
        reply = reply[:1497] + "..."
    
    # We escape XML special characters to avoid breaking the XML structure
    escaped_reply = reply.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    
    twiml_response = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>
        <Body>{escaped_reply}</Body>
    </Message>
</Response>
"""
    print(f"Sending TwiML response ({len(escaped_reply)} chars)")
    return Response(content=twiml_response, media_type="application/xml")

if __name__ == "__main__":
    import uvicorn
    # Allow running server directly using python src/app.py
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    print(f"Starting server on {host}:{port}...")
    uvicorn.run(app, host=host, port=port)
