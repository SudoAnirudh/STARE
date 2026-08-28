from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class TriageInput(BaseModel):
    subject: str = Field(
        ..., description="Subject line of the technical support ticket"
    )
    body: str = Field(..., description="Body content of the support ticket")


class KBMatch(BaseModel):
    title: str
    path: str
    relevance_score: float = 0.0


class TriageOutput(BaseModel):
    product_area: str
    issue_category: str
    urgency_tier: Literal["P1", "P2", "P3", "P4"]
    reasoning: str
    known_issue_match: bool
    relevant_kb_docs: List[KBMatch] = Field(default_factory=list)
    recommended_responder_team: str
    draft_first_response: str
