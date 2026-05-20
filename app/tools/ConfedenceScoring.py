def calculate_confidence(place, evidence, geo_score=0):
    score = 0
    reasons = []

    if evidence["name_found"]:
        score += 25
        reasons.append("+25 exact/strong name match")

    if evidence["website_found"]:
        score += 10
        reasons.append("+10 website exists")

    if evidence["address_match_score"] >= 0.75:
        score += 20
        reasons.append("+20 address similarity")

    elif evidence["address_match_score"] >= 0.45:
        score += 10
        reasons.append("+10 partial address similarity")

    if evidence["category_match"]:
        score += 15
        reasons.append("+15 category match")

    if geo_score >= 0.8:
        score += 15
        reasons.append("+15 geo proximity")

    elif geo_score >= 0.5:
        score += 8
        reasons.append("+8 moderate geo proximity")

    if evidence["multiple_mentions"]:
        score += 10
        reasons.append("+10 multiple independent mentions")

    # penalties

    missing_fields = 0

    if not place.get("location"):
        missing_fields += 1

    if not place.get("url"):
        missing_fields += 1

    if missing_fields >= 2:
        score -= 15
        reasons.append("-15 broken/missing metadata")

    if evidence["suspicious"]:
        score -= 25
        reasons.append("-25 suspicious keywords")

    if evidence["no_web_presence"]:
        score -= 20
        reasons.append("-20 no web presence")

    score = max(0, min(100, score))

    return {
        "confidence_score": score,
        "reasons": reasons,
    }