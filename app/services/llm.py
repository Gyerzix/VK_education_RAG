import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

MODEL_NAME = "gemini-3.5-flash-lite"

api_key = os.getenv("GEMINI_API_KEY")


def generate_response(prompt: str) -> str:

    client = genai.Client(api_key=api_key)

    interaction = client.interactions.create(
        model=MODEL_NAME, 
        input=prompt
    )

    answer = interaction.output_text

    if not answer:
        raise RuntimeError("Gemini вернула пустой ответ.")

    return answer.strip()
