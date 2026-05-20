from typing import TypedDict, List, Annotated
class RawPlace(TypedDict):
    """One result as returned by DDG — title, url, snippet."""
    id:      str
    title:   str
    url:     str
    category: str
    