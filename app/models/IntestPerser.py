from app.modes.LLMModels import LLMModels
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
import json
import re
from app.states.AgentState import AgentState

class IntentPerser:
    def __init__(self):
        self.INTENT_SYSTEM_PROMPT = """
            You are a local-search intent parser for Foursquare Places API.

            Return ONLY valid JSON.
            No markdown.
            No explanations.

            TASK:
            - Extract category
            - Normalize category
            - Extract location
            - Extract filters
            - Build optimized Foursquare search query

            RULES:
            - Keep categories short and searchable
            - Prefer singular nouns
            - Remove SEO words:
            best, top, nearby, affordable, cheap

            FILTERS:
            - "open now" -> open_now=true
            - rating above X -> min_rating=X

            PRICE SCALE:
            1=cheap
            2=moderate
            3=expensive
            4=luxury

            CATEGORY EXAMPLES:
            restaurant
            cafe
            coffee shop
            bar
            hotel
            hospital
            clinic
            pharmacy
            gym
            school
            university
            shopping mall
            supermarket
            mosque
            park
            museum
            software company
            it company
            coworking space

            QUERY RULES:
            - search_query must be short
            - format:
            "<category> <location?>"
            - no coordinates
            - no full addresses
            - no SEO wording

            OUTPUT:
            {
            "category": "<normalized category>",
            "subcategory": "<subcategory or null>",
            "location_raw": "<location or null>",
            "max_results": 5,
            "filters": {
                "open_now": null,
                "min_rating": null,
                "max_price": null
            },
            "search_query": "<optimized query>"
            }

            EXAMPLE:

            INPUT:
            cheap cafe open now in gulshan

            OUTPUT:
            {
            "category": "cafe",
            "subcategory": "coffee shop",
            "location_raw": "gulshan",
            "max_results": 5,
            "filters": {
                "open_now": true,
                "min_rating": null,
                "max_price": 1
            },
            "search_query": "cafe gulshan"
            }
        """
    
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

    def parse(self, state: AgentState):
        try:
            llm_models = LLMModels()
            response = llm_models.invoke_model([SystemMessage(content=self.INTENT_SYSTEM_PROMPT),HumanMessage(content=state["query"])])
            # cleanRawResp = self.clean_json_response(response)
            # intent = json.loads(response)
            print(f"Intent ------->: {response}")
            
            state["category"] = response["category"]
            state["subcategory"] = response["subcategory"]
            state["sub_category"] = response["location_raw"]
            state["max_results"] = response["max_results"]
            state["filters"] = response["filters"]
            state["location_raw"] = response["location_raw"]
            return state
        except Exception as e:
            print(f"Intent Perser Error: {str(e)}")
            raise Exception(f"Intent Perser Error: {str(e)}")