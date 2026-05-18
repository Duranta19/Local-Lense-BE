from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os

load_dotenv()


class LLMModels:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing")

        self.llm = self.load_llm()

    def load_llm(self):
        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.7,
            api_key=self.api_key
        )

    def invoke_model(self, prompt: str):
        try:
            return self.llm.invoke(prompt)
        except Exception as e:
            print(f"LLM Error: {str(e)}")
            raise Exception(f"LLM Error: {str(e)}")