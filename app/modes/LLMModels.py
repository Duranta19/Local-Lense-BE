from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

import os
import json
import re

load_dotenv()


class LLMModels:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.grok_api_key = os.getenv("GROK_API_KEY")

        if not self.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing"
            )

        if not self.grok_api_key:
            raise ValueError(
                "GROK_API_KEY is missing"
            )

        self.current_provider = "gemini"

        self.models = {
            "gemini": self.load_gemini(),
            "grok": self.load_grok(),
        }

    def load_gemini(self):
        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.7,
            api_key=self.gemini_api_key,
        )

    def load_grok(self):
        return ChatGroq(
            model="qwen/qwen3-32b",
            temperature=0.7,
            api_key=self.grok_api_key,
        )

    def switch_provider(self):
        if self.current_provider == "gemini":
            self.current_provider = "grok"
        else:
            self.current_provider = "gemini"

    @staticmethod
    def clean_json_response(text: str):
        """
        Cleans model responses and extracts JSON.
        Handles:
        - markdown json blocks
        - <think>...</think>
        - extra reasoning text
        - multiline JSON
        """

        if not text:
            raise ValueError("Empty response")

        text = text.strip()

        # Remove <think> blocks
        text = re.sub(
            r"<think>.*?</think>",
            "",
            text,
            flags=re.DOTALL | re.IGNORECASE,
        )

        # Remove markdown fences
        text = re.sub(
            r"```json",
            "",
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"```",
            "",
            text,
        )

        text = text.strip()

        # Find first JSON object
        start = text.find("{")
        end = text.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                f"No JSON object found.\nResponse:\n{text}"
            )

        json_text = text[start:end + 1]

        try:
            return json.loads(json_text)

        except json.JSONDecodeError as e:
            raise ValueError(
                f"Invalid JSON response.\n"
                f"Error: {str(e)}\n"
                f"Extracted JSON:\n{json_text}"
            )

    def invoke_model(self, prompt: str):
        try:
            llm = self.models[
                self.current_provider
            ]

            print(
                f"Using: "
                f"{self.current_provider}"
            )

            response = llm.invoke(prompt)

            print("\nRAW RESPONSE:")
            print(response.content)

            parsed_response = (
                self.clean_json_response(
                    response.content
                )
            )

            return parsed_response

        except Exception as e:
            error = str(e).lower()

            print(
                f"{self.current_provider} "
                f"failed: {error}"
            )

            if (
                "429" in error
                or "quota" in error
                or "rate limit" in error
                or "resource exhausted" in error
                or "503 unavailable" in error
            ):
                self.switch_provider()

                print(
                    f"Switching to: "
                    f"{self.current_provider}"
                )

                try:
                    llm = self.models[
                        self.current_provider
                    ]

                    response = llm.invoke(prompt)

                    print(
                        "\nRAW RESPONSE:"
                    )
                    print(response.content)

                    parsed_response = (
                        self.clean_json_response(
                            response.content
                        )
                    )

                    return parsed_response

                except Exception as fallback_error:
                    raise Exception(
                        f"Fallback provider failed: "
                        f"{str(fallback_error)}"
                    )

            raise Exception(
                f"LLM Error: {str(e)}"
            )

