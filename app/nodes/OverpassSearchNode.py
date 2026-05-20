import requests
from typing import List, Dict
from app.states.AgentState import AgentState

_OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# =========================================================
# OSM CATEGORY MAP
# =========================================================

OSM_CATEGORY_MAP: dict[str, List[str]] = {
    # Food & drink
    "restaurant": [
        "amenity=restaurant"
    ],
    "restaurants": [
        "amenity=restaurant"
    ],
    "rooftop restaurant": [
        "amenity=restaurant"
    ],
    "rooftop restaurants": [
        "amenity=restaurant"
    ],
    "cafe": [
        "amenity=cafe"
    ],
    "coffee shop": [
        "amenity=cafe"
    ],
    "coffee shops": [
        "amenity=cafe"
    ],
    "fast food": [
        "amenity=fast_food"
    ],
    "bar": [
        "amenity=bar"
    ],
    "bars": [
        "amenity=bar"
    ],
    "pub": [
        "amenity=pub"
    ],
    "bakery": [
        "shop=bakery"
    ],
    "ice cream": [
        "amenity=ice_cream"
    ],

    # Accommodation
    "hotel": [
        "tourism=hotel"
    ],
    "hotels": [
        "tourism=hotel"
    ],
    "guest house": [
        "tourism=guest_house"
    ],
    "hostel": [
        "tourism=hostel"
    ],

    # Health
    "hospital": [
        "amenity=hospital"
    ],
    "clinic": [
        "amenity=clinic"
    ],
    "pharmacy": [
        "amenity=pharmacy"
    ],
    "doctor": [
        "amenity=doctors"
    ],

    # Shopping
    "supermarket": [
        "shop=supermarket"
    ],
    "grocery": [
        "shop=supermarket",
        "shop=convenience"
    ],
    "mall": [
        "shop=mall"
    ],
    "market": [
        "amenity=marketplace"
    ],

    # Finance
    "bank": [
        "amenity=bank"
    ],
    "atm": [
        "amenity=atm"
    ],

    # Fitness & leisure
    "gym": [
        "leisure=fitness_centre"
    ],
    "fitness": [
        "leisure=fitness_centre"
    ],
    "park": [
        "leisure=park"
    ],
    "playground": [
        "leisure=playground"
    ],
    "swimming pool": [
        "leisure=swimming_pool"
    ],

    # Education
    "school": [
        "amenity=school"
    ],
    "university": [
        "amenity=university"
    ],
    "library": [
        "amenity=library"
    ],

    # Transport
    "fuel station": [
        "amenity=fuel"
    ],
    "petrol station": [
        "amenity=fuel"
    ],
    "parking": [
        "amenity=parking"
    ],

    # Tourism
    "museum": [
        "tourism=museum"
    ],

    # IMPROVED attraction mapping
    "attraction": [
        "tourism=attraction",
        "tourism=viewpoint",
        "natural=beach",
        "leisure=park",
        "historic=*",
    ],

    "mosque": [
        "amenity=place_of_worship",
        "religion=muslim"
    ],

    "temple": [
        "amenity=place_of_worship"
    ],

    # IT & Tech
"software company": [
    "office=it",
],
"it company": [
    "office=it",
],
"web development company": [
    "office=it",
],
"digital marketing agency": [
    "office=company",
],
"coworking space": [
    "office=coworking",
],

# Government & Offices
"government office": [
    "office=government",
],
"post office": [
    "amenity=post_office",
],
"municipality": [
    "office=government",
],

# Legal & Consulting
"law firm": [
    "office=lawyer",
],
"lawyer": [
    "office=lawyer",
],
"accounting firm": [
    "office=accountant",
],
"consulting firm": [
    "office=company",
],
"real estate agency": [
    "office=estate_agent",
],

# Finance & Insurance
"insurance company": [
    "office=insurance",
],
"money exchange": [
    "amenity=bureau_de_change",
],
"microfinance": [
    "office=financial",
],

# Telecom & Internet
"internet provider": [
    "office=telecommunication",
],
"mobile operator": [
    "office=telecommunication",
],
"telecom office": [
    "office=telecommunication",
],

# Logistics & Delivery
"courier service": [
    "office=logistics",
],
"logistics company": [
    "office=logistics",
],
"shipping company": [
    "office=company",
],
"warehouse": [
    "building=warehouse",
],

# Automotive
"car rental": [
    "amenity=car_rental",
],
"car repair": [
    "shop=car_repair",
],
"car wash": [
    "amenity=car_wash",
],
"motorcycle repair": [
    "shop=motorcycle_repair",
],
"tire shop": [
    "shop=tyres",
],

# Beauty & Personal Care
"salon": [
    "shop=hairdresser",
],
"beauty salon": [
    "shop=beauty",
],
"barbershop": [
    "shop=hairdresser",
],
"spa": [
    "leisure=spa",
],

# Home & Maintenance
"electrician": [
    "craft=electrician",
],
"plumber": [
    "craft=plumber",
],
"carpenter": [
    "craft=carpenter",
],
"construction company": [
    "office=company",
],
"hardware store": [
    "shop=hardware",
],

# Printing & Media
"printing press": [
    "shop=copyshop",
],
"photography studio": [
    "shop=photo",
],
"newspaper office": [
    "office=newspaper",
],

# Education Services
"coaching center": [
    "amenity=school",
],
"training center": [
    "office=educational_institution",
],
"language school": [
    "amenity=language_school",
],

# Travel Services
"travel agency": [
    "shop=travel_agency",
],
"visa consultancy": [
    "office=company",
],
"tour operator": [
    "shop=travel_agency",
],

# Event & Entertainment
"event management": [
    "office=company",
],
"cinema": [
    "amenity=cinema",
],
"wedding planner": [
    "office=company",
],

# Religious Services
"church": [
    "amenity=place_of_worship",
    "religion=christian",
],
"buddhist temple": [
    "amenity=place_of_worship",
    "religion=buddhist",
],

# Emergency Services
"police station": [
    "amenity=police",
],
"fire station": [
    "amenity=fire_station",
],

# Animal Services
"veterinary clinic": [
    "amenity=veterinary",
],
"pet shop": [
    "shop=pet",
],

# Manufacturing
"factory": [
    "landuse=industrial",
],
"garment factory": [
    "industrial=garment",
],
}

# =========================================================
# CATEGORY RADIUS
# =========================================================

CATEGORY_RADIUS = {
    "restaurant": 2000,
    "restaurants": 2000,
    "cafe": 1500,
    "coffee shop": 1500,
    "hotel": 5000,
    "hotels": 5000,
    "hospital": 5000,
    "park": 5000,
    "attraction": 15000,
}


# =========================================================
# HELPERS
# =========================================================

def _category_to_osm_filters(category: str) -> List[str]:
    key = category.strip().lower()

    if key in OSM_CATEGORY_MAP:
        return OSM_CATEGORY_MAP[key]

    # fallback fuzzy name search
    return [f'name~"{category}",i']


def _osm_filter_to_query(filter_str: str) -> str:
    """
    Converts:
        amenity=restaurant
        historic=*
    into valid Overpass filter syntax.
    """

    if "=" in filter_str:
        k, v = filter_str.split("=", 1)

        # wildcard support
        if v == "*":
            return k

        return f'{k}="{v}"'

    return filter_str


def _build_overpass_query(
    lat: float,
    lng: float,
    radius: int,
    filters: List[str]
) -> str:

    parts = []

    for f in filters:
        q = _osm_filter_to_query(f)

        parts.append(
            f'  node[{q}](around:{radius},{lat},{lng});'
        )

        parts.append(
            f'  way[{q}](around:{radius},{lat},{lng});'
        )

        parts.append(
            f'  relation[{q}](around:{radius},{lat},{lng});'
        )

    union_body = "\n".join(parts)

    return (
        "[out:json][timeout:25];\n"
        "(\n"
        f"{union_body}\n"
        ");\n"
        "out center 20;"
    )


def _get_best_name(tags: dict) -> str:
    """
    Prefer English name.
    """

    return (
        tags.get("name:en")
        or tags.get("name")
        or tags.get("brand")
        or "Unnamed Place"
    )


def _extract_address(tags: dict) -> str:
    """
    Build readable address.
    """

    parts = [
        tags.get("addr:housenumber", ""),
        tags.get("addr:street", ""),
        tags.get("addr:suburb", ""),
        tags.get("addr:city", ""),
    ]

    address = ", ".join(p for p in parts if p)

    return address or tags.get("addr:full", "")


# =========================================================
# MAIN NODE
# =========================================================

def overpass_search_node(state: AgentState) -> AgentState:

    category = state["category"].strip().lower()

    radius = state.get(
        "radius_meters",
        CATEGORY_RADIUS.get(category, 3000)
    )
    OVERPASS_PROMPT_TEMPLATE = state["overpass_query"]

    def build_overpass_prompt(lat: float, lng: float) -> str:
        return OVERPASS_PROMPT_TEMPLATE.format(
            lat=lat,
            lng=lng,
        )
    query = build_overpass_prompt(lat=state["lat"], lng=state["lng"])
    print("========Overpass Query========")
    print(query)
    print("==============================")
    try:
        resp = requests.post(
            _OVERPASS_URL,
            data={"data": query},
            timeout=30,
            headers={
                "User-Agent": "LangGraph-SearchAgent/1.0"
            },
        )

        resp.raise_for_status()

        data = resp.json()

    except requests.RequestException:
        return {
            "overpass_query": query,
            "raw_places": [],
        }

    raw_places: List[Dict] = []

    seen = set()

    for el in data.get("elements", []):

        tags = el.get("tags", {})

        name = _get_best_name(tags)

        if not name or name == "Unnamed Place":
            continue

        # ==========================================
        # COORDINATES
        # ==========================================

        if el["type"] == "node":
            lat = el.get("lat", 0.0)
            lng = el.get("lon", 0.0)

        else:
            center = el.get("center", {})

            lat = center.get("lat", 0.0)
            lng = center.get("lon", 0.0)

        # ==========================================
        # DEDUPLICATION
        # ==========================================

        dedupe_key = (name, round(lat, 5), round(lng, 5))

        if dedupe_key in seen:
            continue

        seen.add(dedupe_key)

        # ==========================================
        # ADDRESS
        # ==========================================

        address = _extract_address(tags)

        osm_type = (
            tags.get("amenity")
            or tags.get("shop")
            or tags.get("tourism")
            or tags.get("leisure")
            or tags.get("natural")
            or tags.get("historic")
            or "place"
        )

        snippet_parts = [osm_type.capitalize()]

        if address:
            snippet_parts.append(address)

        snippet = " • ".join(snippet_parts)

        # ==========================================
        # OSM URL
        # ==========================================

        osm_url = (
            f"https://www.openstreetmap.org/"
            f"{el['type']}/{el['id']}"
        )

        raw_places.append({
            "title": name,
            "url": osm_url,
            "snippet": snippet,
            "latitude": lat,
            "longitude": lng,
        })

        if len(raw_places) >= state.get("max_results", 10):
            break

    return {
        "raw_places": raw_places,
    }