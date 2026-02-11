from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv

load_dotenv()

google_api_key = os.getenv('google_api_key')

llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview",
    temperature = 0,
    google_api_key = google_api_key
)