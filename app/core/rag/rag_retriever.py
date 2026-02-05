from data.knowledge import KNOWLEDGE_BASE


def retrieve_knowledge_by_intent(
    intent: str,
    language: str,
    limit: int = 5
) -> list[str]:
    """
    Retrieve approved knowledge chunks by intent and language.
    """

    results = []

    for entry in KNOWLEDGE_BASE:
        if entry["intent"] == intent and entry["language"] == language:
            results.append(entry["content"])

        if len(results) >= limit:
            break

    return results
