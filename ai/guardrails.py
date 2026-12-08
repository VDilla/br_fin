import re
REFUSAL = "I can help you understand the task, plan your approach, or check coverage, but I cannot write the assignment for you."
def is_generation_request(text: str) -> bool:
    patterns = (r"write (my|the) (essay|assignment|report)", r"do (my|the) assignment", r"complete (my|the) (essay|assignment|report)", r"rewrite my")
    return any(re.search(pattern, (text or "").lower()) for pattern in patterns)
def guard_request(text: str):
    return REFUSAL if is_generation_request(text) else None
