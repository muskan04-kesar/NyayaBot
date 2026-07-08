# NyayaBot: Multi-Lingual Legal Assistant via WhatsApp

> **NyayaBot** is an AI-powered, multi-lingual legal assistant engineered to simplify the **Bharatiya Nyaya Sanhita (BNS) 2023** for everyday citizens. Designed primarily to support survivors and individuals intimidated by legal procedures, NyayaBot abstracts complex legal jargon into actionable, simple steps (like how to file an FIR) delivered in local languages via text or voice commands.

---

## ✨ Features

- 🗣️ **Multi-Lingual Support** — Works in English, Hindi, Tamil, Marathi, and more
- 🎙️ **Voice Note Support** — Accepts WhatsApp voice messages and transcribes them using Gemini AI
- ⚖️ **BNS 2023 RAG Engine** — Retrieves relevant sections of the Bharatiya Nyaya Sanhita using semantic vector search (ChromaDB)
- 🤖 **Gemini-Powered Responses** — Uses Google Gemini 1.5 Flash to generate clear, human-friendly legal guidance
- 📱 **WhatsApp Interface** — Deployed via Twilio's WhatsApp API — no app download needed
- 🚀 **FastAPI Backend** — Lightweight, async server with a clean webhook endpoint

---

## 🏗️ Architecture

```
User (WhatsApp)
      │
      ▼
  Twilio API
      │
      ▼
 FastAPI Server  (/webhook/whatsapp)
      │
      ├─── Voice Note? ──► Gemini Transcription
      │
      ├─── Text Query ──► ChromaDB Vector Search (BNS Sections)
      │                          │
      │                          ▼
      └─────────────────► Gemini 1.5 Flash (RAG Prompt)
                                 │
                                 ▼
                        TwiML Response ──► WhatsApp Reply
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI + Uvicorn |
| AI / LLM | Google Gemini 1.5 Flash |
| Vector Database | ChromaDB |
| Messaging | Twilio WhatsApp API |
| Tunneling (Dev) | Ngrok |
| Language | Python 3.10+ |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- A [Twilio account](https://www.twilio.com/) with WhatsApp Sandbox enabled
- A [Google Gemini API Key](https://aistudio.google.com/)
- [Ngrok](https://ngrok.com/) (for local development)

### 1. Clone the Repository

```bash
git clone https://github.com/muskan04-kesar/NyayaBot.git
cd NyayaBot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE_NUMBER=whatsapp:+14155238886
PORT=8000
HOST=0.0.0.0
```

### 5. Initialize the Database

Parse the BNS PDF and populate ChromaDB:

```bash
python parse_bns.py
```

### 6. Run the Server

```bash
python -m src.app
```

The server will start at `http://0.0.0.0:8000`.

### 7. Expose Locally with Ngrok

In a new terminal:

```bash
ngrok http 8000
```

Copy the `https://` forwarding URL and set it as your Twilio WhatsApp webhook:

```
https://<your-ngrok-url>/webhook/whatsapp
```

---

## 💬 How to Use

1. **Join the Twilio WhatsApp Sandbox** by sending the join code to `+1 415 523 8886`
2. **Send a message** describing your situation in any language:
   - *"Someone stole my motorcycle"*
   - *"रास्ते में मेरा मोबाइल छीन लिया"* (Hindi)
   - *"ஒரு நபர் என்னை அடித்தார்"* (Tamil)
3. **Send a voice note** — NyayaBot will transcribe and process it automatically
4. Receive a **clear, step-by-step legal response** citing relevant BNS 2023 sections

---

## 🧪 Running Tests

```bash
python test_nyayabot.py
```

This runs:
- ChromaDB connection check
- Semantic search tests (offline)
- End-to-end Gemini RAG tests (requires API key in `.env`)

---

## 📁 Project Structure

```
NyayaBot/
├── src/
│   ├── app.py          # FastAPI server & WhatsApp webhook
│   ├── legal_bot.py    # Gemini prompt engineering & response generation
│   ├── database.py     # ChromaDB vector store setup & search
│   └── config.py       # Environment variable loading
├── data/
│   └── bns_sections.json   # Parsed BNS 2023 sections
├── parse_bns.py        # PDF parsing & ChromaDB ingestion script
├── extract_raw.py      # Raw text extraction from BNS PDF
├── test_nyayabot.py    # Local test runner
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
└── README.md
```

---

## ⚠️ Security Notes

- **Never commit your `.env` file.** It is listed in `.gitignore`.
- Rotate your API keys if they are ever accidentally exposed.
- Use `.env.example` as a safe template to share with collaborators.

---

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [Bharatiya Nyaya Sanhita 2023](https://legislative.gov.in/) — Ministry of Law and Justice, Government of India
- [Google Gemini](https://deepmind.google/technologies/gemini/) for LLM capabilities
- [ChromaDB](https://www.trychroma.com/) for vector search
- [Twilio](https://www.twilio.com/) for WhatsApp API integration
