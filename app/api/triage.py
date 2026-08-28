from fastapi import APIRouter, HTTPException, status
from app.schemas.triage import TriageInput, TriageOutput
from app.services.triage_service import TriageService

router = APIRouter(prefix="", tags=["Triage"])
triage_service = TriageService()


@router.post(
    "/triage",
    response_model=TriageOutput,
    status_code=status.HTTP_200_OK,
    summary="Triage Support Ticket",
    description="Analyzes incoming support ticket, classifies urgency & product area, retrieves KB evidence, and drafts response.",
)
def triage_ticket_endpoint(payload: TriageInput) -> TriageOutput:
    if not payload.subject.strip() and not payload.body.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ticket subject and body cannot both be empty.",
        )
    try:
        return triage_service.triage_ticket(payload)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Triage processing error: {str(e)}",
        )
