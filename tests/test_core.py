from ai.guardrails import guard_request
from ai.nlp.brief_breakdown import breakdown
from ai.nlp.rubric_parser import parse_rubric
from ai.rag.answer import answer_question, NOT_FOUND
from backend.services.planner import build_plan
from backend.services.review_service import review_text

def test_guardrail_refuses_assignment_generation():
    assert guard_request("Write my essay")

def test_brief_breakdown_marks_found_values_as_stated():
    result = breakdown([{"file":"brief.txt","page":1,"text":"Word limit: 1,500 words. Submit by 20 December 2030."}])
    assert result["word_limit"]["value"] == "1,500 words"
    assert result["word_limit"]["status"] == "stated"
    assert result["deadline"]["status"] == "stated"

def test_rubric_marks_are_preserved():
    criteria = parse_rubric([{"page":1,"text":"Research quality: 25%"}])
    assert criteria[0]["marks"] == "25%"

def test_rag_cites_a_supporting_document():
    result = answer_question("What is the word limit?", [{"file":"brief.pdf","page":2,"text":"The word limit is 1,500 words."}])
    assert "1,500 words" in result["answer"]
    assert result["citations"][0]["page"] == 2

def test_rag_says_when_information_is_missing():
    result = answer_question("When is the exam?", [{"file":"notes.txt","page":1,"text":"The report is about cloud services."}])
    assert result["answer"] == NOT_FOUND

def test_planner_has_five_stages():
    assert len(build_plan("2030-12-20", 5, "Medium")["bars"]) == 5

def test_review_is_not_a_grade():
    result = review_text("A sample draft with enough words. " * 40)
    assert "grade" not in result
