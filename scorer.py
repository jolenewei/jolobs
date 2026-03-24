"""Score jobs against a user profile. Returns 0-100."""


SAMPLE_PROFILE = {
    "target_titles": ["software engineer", "backend engineer", "backend developer"],
    "seniority": ["senior", "staff", "mid"],
    "preferred_locations": ["remote", "san francisco", "new york"],
    "remote_ok": True,
    "positive_keywords": ["python", "distributed systems", "kubernetes", "aws", "api", "microservices"],
    "negative_keywords": ["clearance required", ".net", "php", "junior"],
    "min_score": 40,
}


def _title_score(title, profile):
    """0-30 points: how well does the job title match target titles."""
    title_lower = title.lower()
    best = 0
    for target in profile["target_titles"]:
        # Count overlapping words
        target_words = set(target.lower().split())
        title_words = set(title_lower.split())
        overlap = len(target_words & title_words)
        if target_words:
            ratio = overlap / len(target_words)
            best = max(best, ratio)
    return round(best * 30)


def _seniority_score(title, profile):
    """0-15 points: does the title match desired seniority level."""
    title_lower = title.lower()
    for keyword in profile["seniority"]:
        if keyword.lower() in title_lower:
            return 15
    return 0


def _location_score(location, profile):
    """0-15 points: location alignment."""
    if not location:
        # No location listed — give partial credit if remote_ok
        return 10 if profile["remote_ok"] else 0

    loc_lower = location.lower()
    if "remote" in loc_lower and profile["remote_ok"]:
        return 15

    for pref in profile["preferred_locations"]:
        if pref.lower() in loc_lower:
            return 15

    return 0


def _keyword_score(description, profile):
    """0-20 points for positive keywords, up to -10 for negative keywords."""
    if not description:
        return 0

    desc_lower = description.lower()

    # Positive keywords: each match gets a share of 20 points
    positives = profile["positive_keywords"]
    if positives:
        hits = sum(1 for kw in positives if kw.lower() in desc_lower)
        pos_score = round((hits / len(positives)) * 20)
    else:
        pos_score = 0

    # Negative keywords: each match deducts points
    negatives = profile["negative_keywords"]
    if negatives:
        neg_hits = sum(1 for kw in negatives if kw.lower() in desc_lower)
        neg_score = min(neg_hits * 5, 10)  # cap at -10
    else:
        neg_score = 0

    return pos_score - neg_score


def score_job(row, profile=SAMPLE_PROFILE):
    """Score a single job row (from a DataFrame) against the profile. Returns 0-100."""
    title = str(row.get("title", ""))
    location = str(row.get("location", ""))
    description = str(row.get("description", ""))

    total = (
        _title_score(title, profile)
        + _seniority_score(title, profile)
        + _location_score(location, profile)
        + _keyword_score(description, profile)
    )

    return max(0, min(100, total))


def score_and_filter(jobs_df, profile=SAMPLE_PROFILE):
    """Score all jobs, filter by min_score, return sorted DataFrame."""
    jobs_df = jobs_df.copy()
    jobs_df["score"] = jobs_df.apply(lambda row: score_job(row, profile), axis=1)
    filtered = jobs_df[jobs_df["score"] >= profile["min_score"]]
    return filtered.sort_values("score", ascending=False)
