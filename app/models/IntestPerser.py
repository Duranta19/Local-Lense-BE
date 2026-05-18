from app.modes.LLMModels import LLMModels
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
import json
import re

class IntentPerser:
    def __init__(self):
        self.INTENT_SYSTEM_PROMPT = """\
            You are an intent parser for a local-search pipeline.
            Analyse the user query and return ONLY a valid JSON object – no markdown, no extra text.
            Required JSON structure:
            {
            "category":      "<e.g. restaurant | coffee shop | pharmacy | gym | hotel>",
            "subcategory":   "<more specific type OR null>",
            "location_raw":  "<exact location phrase from query, e.g. 'near me' | 'downtown Austin' | 'Irvine CA'>",
            "max_results":   <integer, default 5>,
            "filters": {
                "open_now":   <true | false | null>,
                "min_rating": <float 1-5 | null>,
                "max_price":  <"$" | "$$" | "$$$" | null>
            },
            "search_query":  "<short DuckDuckGo search string, e.g. 'sushi restaurants downtown Austin TX'>"
            }"""
    
    def clean_json_response(self, text: str):
        """
        Removes markdown wrappers like ```json ... ```
        """

        text = text.strip()

        # Remove markdown code blocks
        text = re.sub(r"^```json", "", text)
        text = re.sub(r"^```", "", text)
        text = re.sub(r"```$", "", text)

        return text.strip()

    def parse(self, query: str):
        try:
            llm_models = LLMModels()
            response = llm_models.invoke_model([SystemMessage(content=self.INTENT_SYSTEM_PROMPT),HumanMessage(content=query)])
            cleanRawResp = self.clean_json_response(response.content)
            intent = json.loads(cleanRawResp)
            print(f"Intent ------->: {intent}")
            return {
                "intent": intent
            }
        except Exception as e:
            print(f"Intent Perser Error: {str(e)}")
            raise Exception(f"Intent Perser Error: {str(e)}")