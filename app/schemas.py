from pydantic import BaseModel
from typing import List

class QueryRequest(BaseModel):
    question: str

class Source(BaseModel):
    page: str
    source: str
    content_preview: str

class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[Source]
    num_sources: int

class StatusResponse(BaseModel):
    status: str
    message: str

