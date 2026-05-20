import os
import uuid
import requests

from app.states.AgentState import AgentState
from dotenv import load_dotenv

load_dotenv()


class FoursquareSearchService:

    BASE_URL = "https://places-api.foursquare.com/places/search"

    API_VERSION = "2025-02-05"

    def __init__(self):
        self.api_key = os.getenv("FSQ_SERVICE_KEY")
        if not self.api_key:
            raise ValueError("FSQ_SERVICE_KEY is missing")

    def search_places_fsq(
        self,
        state: AgentState,
    ) -> dict:

        lat      = state["lat"]
        lng      = state["lng"]
        category = state["category"]
        filters  = state.get("filters", {}) or {}

        headers = {
            # ✅ Fix 1: new Places API requires "Bearer" prefix
            "Authorization":        f"{self.api_key}",
            "X-Places-Api-Version": self.API_VERSION,
            "Accept":               "application/json",
        }

        params = {
            "query":  category,
            "ll":     f"{lat},{lng}",
            "radius": 5000,
        }

        if filters.get("open_now") is True:
            params["open_now"] = True

        if filters.get("min_price") is not None:
            params["min_price"] = filters["min_price"]

        if filters.get("max_price") is not None:
            params["max_price"] = filters["max_price"]

        try:
            url = "https://places-api.foursquare.com/places/search"

            headers = {
                "X-Places-Api-Version": "2025-06-17",
                "accept": "application/json",
                "authorization": "Bearer 4GMM3Z50J0OGI3PODMUENENVMTC2TBA4EIGI3GUBTIMPLNUY"
            }

            response = requests.get(url, params=params, headers=headers)
            response.raise_for_status()

        except requests.HTTPError as e:
            status = e.response.status_code
            body   = e.response.text

            if status == 401:
                raise PermissionError(
                    "Foursquare auth failed — check FSQ_SERVICE_KEY"
                ) from e
            elif status == 400:
                raise ValueError(
                    f"Bad Foursquare request: {body}"
                ) from e
            elif status == 429:
                raise RuntimeError(
                    "Foursquare rate limit hit — slow down or upgrade your plan"
                ) from e
            else:
                raise RuntimeError(
                    f"Foursquare API error {status}: {body}"
                ) from e

        data = response.json()
        searchResult = []
        for place in data.get("results", []):
            searchResult.append({
                "id": place.get("fsq_place_id"),
                "title": place.get("name"),
                "category": place['categories'][0].get("name"),
                "location": place["location"].get("address"),
                "url": place.get("placemaker_url"),
                
            })
        print("SEARCH RESULT FROM FOURSQUARE : ", searchResult)
        state["raw_places"] = searchResult
        return state