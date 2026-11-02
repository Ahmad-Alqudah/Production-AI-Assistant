import re


def normalize_query(query: str) -> str:
    """
    Normalize common support schedule questions
    to terminology used in the knowledge base.
    """

    text = query.strip().lower()

    tokens = set(re.findall(r"[a-z0-9]+", text))

    support_terms = {"support", "helpdesk"}
    schedule_terms = {
        "hours", "hour", "schedule",
        "available", "availability", "open",
    }

    if (
        tokens.intersection(support_terms)
        and tokens.intersection(schedule_terms)
    ):
        return "technical support available"

    return query
