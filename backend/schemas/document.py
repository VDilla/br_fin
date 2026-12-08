from pydantic import BaseModel, Field

class TextDocumentRequest(BaseModel):
    text: str = Field(min_length=1, max_length=200000)
    role: str = "brief"
