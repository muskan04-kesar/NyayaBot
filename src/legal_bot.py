from google import genai
from google.genai import types
from src import config

# Initialize the new genai client
client = genai.Client(api_key=config.GEMINI_API_KEY)


def format_context(hits):
    """Formats retrieved BNS hits for the LLM prompt."""
    if not hits:
        return "No relevant BNS sections found."

    formatted = []
    for hit in hits:
        formatted.append(f"--- {hit['title']} ---\n{hit['content']}\n")
    return "\n".join(formatted)


def generate_legal_response(query: str, hits: list):
    """
    Sends the user query and the retrieved BNS context to the Gemini API
    and returns the model's generated response.
    """
    context_str = format_context(hits)

    prompt = f"""
USER QUERY: {query}

RETRIEVED LEGAL CONTEXT (BNS 2023):
{context_str}

Please generate the simplified legal guidance. Remember the safety rules, the disclaimer, and the language mirroring requirements.
"""

    try:
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=config.SYSTEM_INSTRUCTION,
            ),
        )
        return response.text
    except Exception as e:
        return f"Error communicating with AI reasoning layer: {str(e)}"


def process_voice_message(audio_bytes: bytes, mime_type: str, hits: list):
    """
    Directly feeds audio data to Gemini alongside the text prompt
    to perform speech-to-text, translation, and legal reasoning in one step.
    """
    context_str = format_context(hits)

    prompt = f"""
The user has sent a voice message.
1. Transcribe the audio first to understand the crime/issue.
2. Based on the transcription, match it with the provided BNS 2023 legal context.
3. Respond in the SAME language spoken by the user in the voice note.
4. Output a simplified legal explanation, BNS section numbers, and step-by-step FIR steps.
5. Remember to include the disclaimer at the beginning, translated into the spoken language.

RETRIEVED LEGAL CONTEXT (BNS 2023):
{context_str}
"""

    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)

    try:
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=[audio_part, prompt],
            config=types.GenerateContentConfig(
                system_instruction=config.SYSTEM_INSTRUCTION,
            ),
        )
        return response.text
    except Exception as e:
        return f"Error processing audio note with Gemini API: {str(e)}"


if __name__ == "__main__":
    test_hits = [
        {
            "section": 303,
            "title": "Section 303: Theft",
            "content": "303. (1) Whoever, intending to take dishonestly any movable property out of the possession of any person without that person's consent, moves that property in order to such taking, is said to commit theft."
        }
    ]
    print("Testing generate_legal_response...")
    try:
        res = generate_legal_response("Someone stole my watch yesterday night.", test_hits)
        print(res[:300] + "...")
    except Exception as e:
        print(f"Test failed: {e}")
