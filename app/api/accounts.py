from fastapi import APIRouter, HTTPException, status
from app.schemas.account import AccountBriefOutput
from app.services.account_service import AccountNotFoundError, AccountService

router = APIRouter(prefix="/accounts", tags=["Accounts"])
account_service = AccountService()


@router.get(
    "/{account_id}/brief",
    response_model=AccountBriefOutput,
    status_code=status.HTTP_200_OK,
    summary="Get TAM Account Health Brief",
    description="Generates a QBR-ready 3-section account health brief for the specified account ID based on 90-day ticket history.",
)
def get_account_brief_endpoint(account_id: str) -> AccountBriefOutput:
    if not account_id or not account_id.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account ID must be specified.",
        )
    try:
        return account_service.generate_account_brief(account_id)
    except AccountNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Account '{account_id}' not found.",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Account brief processing error: {str(e)}",
        )
