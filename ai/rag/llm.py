"""Optional LLM rewriting is disabled until a grounding-checked adapter is configured."""
def rewrite_grounded_answer(answer: str, excerpts: list[str]) -> str:
    # Safe default: retain the source-derived extractive answer.
    return answer
