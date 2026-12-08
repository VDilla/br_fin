from pydantic import BaseModel, Field

class Evidence(BaseModel):
    sentence: str
    page: int = Field(ge=1)
    file: str

class BreakdownField(BaseModel):
    value: str
    status: str
    evidence: Evidence | None = None

class BriefBreakdown(BaseModel):
    tasks: BreakdownField
    deliverables: BreakdownField
    deadline: BreakdownField
    word_limit: BreakdownField
