import time
import requests
from app.states.AgentState import AgentState


class LocationResolver:
    def __init__(self):
        self.session = requests.Session()

        self._last_request_time = 0

        self._NOMINATIM_HEADERS = {
            "User-Agent": "local-bus-app/1.0",
            "Accept-Language": "en"
        }

    def _ip_to_location(
        self,
        ip: str | None = None
    ) -> dict:
        """
        Resolve approximate location from IP.
        """

        url = "https://ipwho.is/"

        if ip:
            url += ip

        resp = self.session.get(
            url,
            timeout=8
        )

        resp.raise_for_status()

        data = resp.json()

        if not data.get("success", True):
            raise ValueError("IP geolocation failed")

        return {
            "lat": float(data["latitude"]),
            "lng": float(data["longitude"]),
            "display_name": (
                f"{data.get('city', '')}, "
                f"{data.get('region', '')}, "
                f"{data.get('country', '')}"
            ),
            "source": "ip_geolocation",
        }


    def _rate_limit(self):
        """
        Nominatim allows max 1 request/sec.
        """

        elapsed = time.time() - self._last_request_time

        if elapsed < 1:
            time.sleep(1 - elapsed)

        self._last_request_time = time.time()

    # def _name_to_location(
    #     self,
    #     place: str
    # ) -> dict:
    #     """
    #     Convert place name -> lat/lng using Nominatim.
    #     """

    #     self._rate_limit()

    #     place = place.strip()

    #     if "bangladesh" not in place.lower():
    #         place = f"{place}, Bangladesh"

    #     resp = self.session.get(
    #         "https://nominatim.openstreetmap.org/search",
    #         params={
    #             "q": place,
    #             "format": "jsonv2",
    #             "limit": 1,
    #             "addressdetails": 1
    #         },
    #         headers=self._NOMINATIM_HEADERS,
    #         timeout=10,
    #     )

    #     resp.raise_for_status()

    #     results = resp.json()

    #     if not results:
    #         raise ValueError(
    #             f"No location found for '{place}'"
    #         )

    #     best = results[0]

    #     return {
    #         "lat": float(best["lat"]),
    #         "lng": float(best["lon"]),
    #         "display_name": best.get(
    #             "display_name",
    #             place
    #         ),
    #         "source": "nominatim",
    #     }

    def _name_to_location(
        self,
        place: str
    ) -> dict:
        """
        Convert place name -> lat/lng using Nominatim.
        Searches the place as given first; falls back to
        appending ', Bangladesh' only when no results are found.
        """
        self._rate_limit()

        place = place.strip()

        # --- build candidate queries (preserve original casing) ---
        candidates = [place]

        # Add a Bangladesh-scoped fallback only if the user didn't
        # already specify Bangladesh (or any other country via a comma).
        already_scoped = (
            "bangladesh" in place.lower()
            or "," in place
        )
        if not already_scoped:
            candidates.append(f"{place}, Bangladesh")

        # --- try each candidate in order, return on first hit ---
        last_error: Exception | None = None

        for query in candidates:
            self._rate_limit()

            resp = self.session.get(
                "https://nominatim.openstreetmap.org/search",
                params={
                    "q": query,
                    "format": "jsonv2",
                    "limit": 1,
                    "addressdetails": 1,
                },
                headers=self._NOMINATIM_HEADERS,
                timeout=10,
            )

            resp.raise_for_status()
            results = resp.json()

            if results:
                best = results[0]
                return {
                    "lat": float(best["lat"]),
                    "lng": float(best["lon"]),
                    "display_name": best.get("display_name", query),
                    "source": "nominatim",
                }

            last_error = ValueError(f"No location found for '{query}'")

        raise last_error

    # ------------------------------------------------------------------
    # BOUNDING BOX
    # ------------------------------------------------------------------

    def _add_bbox(
        self,
        loc: dict,
        delta_deg: float = 0.05
    ) -> dict:
        """
        Attach bounding box around coordinates.
        """

        lat = loc["lat"]
        lng = loc["lng"]

        loc["bbox"] = {
            "south": lat - delta_deg,
            "north": lat + delta_deg,
            "west": lng - delta_deg,
            "east": lng + delta_deg,
        }

        return loc

    # ------------------------------------------------------------------
    # MAIN RESOLVER
    # ------------------------------------------------------------------

    def resolve(self, state: AgentState) -> dict:
        """
        Resolve raw location string into coordinates.
        """
        raw_location = state["location_raw"]
        raw_location = (
            raw_location or "near me"
        ).lower().strip()

        near_me_phrases = {
            "near me",
            "here",
            "nearby",
            "my location",
            "current location",
            "arround me",
        }

        if (
            raw_location in near_me_phrases
            or "near me" in raw_location
        ):
            loc = self._ip_to_location(user_ip)
        else:
            loc = self._name_to_location(raw_location)

        loc = self._add_bbox(loc)

        state["lat"] = loc["lat"]
        state["lng"] = loc["lng"]
        state["location_name"] = loc["display_name"]

        return state