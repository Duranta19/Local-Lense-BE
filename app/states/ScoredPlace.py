from typing import TypedDict
class ScoredPlace(TypedDict):
    """A verified, scored place produced by the LLM node."""
    name:               str
    address:            str
    description:        str
    verified_location:  bool    # LLM confirmed it's in the target area
    rating_found:       str     # e.g. "4.6/5", "4.8 stars", "not found"
    review_summary:     str     # key sentences pulled from reviews
    score:              float   # 0.0 – 10.0
    score_reason:       str     # one-line explanation of the score