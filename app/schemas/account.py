from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class RiskFlag(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    risk_type: str = Field(..., alias="risk", description="Type/name of the risk")
    severity: str = Field(..., description="Risk severity (High, Medium, Low)")
    ticket_id: str = Field(..., description="ID of the source ticket")
    direct_quote: str = Field(..., description="Exact quote from the source ticket")
    explanation: str = Field(..., description="Explanation of why this constitutes a risk")


class AccountBriefOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    account_id: str
    company: str
    executive_summary: str = Field(
        ..., description="3-5 sentence summary of current account situation"
    )
    open_risks_and_flagged_issues: List[RiskFlag] = Field(
        default_factory=list,
        alias="open_risks",
        description="List of evidence-backed risk flags",
    )
    recommended_talking_points: List[str] = Field(
        default_factory=list,
        alias="talking_points",
        description="Actionable QBR talking points for TAM",
    )
