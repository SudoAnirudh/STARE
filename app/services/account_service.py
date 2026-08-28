import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from app.config import settings
from app.repositories.account_repository import AccountRepository
from app.repositories.ticket_repository import TicketRepository
from app.schemas.account import AccountBriefOutput, RiskFlag
from app.services.llm_service import LLMService
from app.services.risk_service import RiskService


class AccountNotFoundError(Exception):
    def __init__(self, account_id: str):
        self.account_id = account_id
        super().__init__(f"Account not found: {account_id}")


class AccountService:

    def __init__(
        self,
        account_repo: Optional[AccountRepository] = None,
        ticket_repo: Optional[TicketRepository] = None,
        llm_service: Optional[LLMService] = None,
    ):
        self.account_repo = account_repo or AccountRepository()
        self.ticket_repo = ticket_repo or TicketRepository()
        self.llm_service = llm_service or LLMService()
        self.prompt_dir = Path("app/prompts/account")
        self._load_prompts()

    def _load_prompts(self) -> None:
        sys_file = self.prompt_dir / "system_v1.txt"
        usr_file = self.prompt_dir / "user_v1.txt"

        if sys_file.exists():
            self.system_prompt_template = sys_file.read_text(encoding="utf-8")
        else:
            self.system_prompt_template = "You are an AI assistant supporting Technical Account Managers."

        if usr_file.exists():
            self.user_prompt_template = usr_file.read_text(encoding="utf-8")
        else:
            self.user_prompt_template = "Create brief for account {account_id}"

    def generate_account_brief(self, account_id: str) -> AccountBriefOutput:
        account = self.account_repo.get_account(account_id)
        if not account:
            raise AccountNotFoundError(account_id)

        company = account.get("company", "Unknown Company")
        recent_tickets = self.ticket_repo.get_recent_tickets(account_id, days=90)

        # Build candidate risks deterministically
        candidate_risks = RiskService.extract_risk_candidates(recent_tickets)

        # Format tickets for LLM context
        tickets_formatted = ""
        if recent_tickets:
            for t in recent_tickets:
                tickets_formatted += (
                    f"- Ticket ID: {t.get('ticket_id')}\n"
                    f"  Subject: {t.get('subject')}\n"
                    f"  Urgency: {t.get('urgency')}\n"
                    f"  Created: {t.get('created_at')}\n"
                    f"  Body: {t.get('body')}\n\n"
                )
        else:
            tickets_formatted = "No tickets submitted in the last 90 days."

        # Format account summary
        account_summary_formatted = json.dumps(account, indent=2)

        user_prompt = self.user_prompt_template.format(
            account_id=account_id,
            account_summary=account_summary_formatted,
            tickets_90_days=tickets_formatted,
            extracted_risk_evidence=json.dumps(candidate_risks, indent=2),
        )

        raw_result = self.llm_service.generate_json(
            self.system_prompt_template, user_prompt
        )

        return self._post_process_and_validate(
            account_id, company, recent_tickets, candidate_risks, raw_result
        )

    def _post_process_and_validate(
        self,
        account_id: str,
        company: str,
        recent_tickets: List[Dict[str, Any]],
        candidate_risks: List[Dict[str, Any]],
        raw_result: Dict[str, Any],
    ) -> AccountBriefOutput:
        # Build map of ticket_id -> ticket object for exact quote validation
        tickets_map = {t["ticket_id"]: t for t in recent_tickets if "ticket_id" in t}

        # Extract proposed risks from LLM output or fall back to candidate risks
        proposed_risks = raw_result.get("open_risks_and_flagged_issues") or raw_result.get("open_risks")
        if not proposed_risks and candidate_risks:
            proposed_risks = candidate_risks

        # Enforce exact quote validation in Python
        verified_risk_objs = []
        if proposed_risks:
            verified_risk_dicts = RiskService.sanitize_and_verify_risks(
                tickets_map, proposed_risks
            )
            for r in verified_risk_dicts:
                verified_risk_objs.append(
                    RiskFlag(
                        risk_type=r["risk"],
                        severity=r["severity"],
                        ticket_id=r["ticket_id"],
                        direct_quote=r["direct_quote"],
                        explanation=r["explanation"],
                    )
                )

        # Executive summary requirement: 3-5 sentences
        exec_summary = raw_result.get("executive_summary", "")
        sentences = [s.strip() for s in exec_summary.split(".") if len(s.strip()) > 5]

        if len(sentences) < 3 or len(sentences) > 5:
            # Construct a clean 4-sentence summary
            tkt_count = len(recent_tickets)
            risk_count = len(verified_risk_objs)
            exec_summary = (
                f"{company} ({account_id}) currently maintains an active service relationship with our platform. "
                f"Over the last 90 days, the customer submitted {tkt_count} support tickets, triggering {risk_count} evidence-backed risk flags. "
                "Technical escalations primarily focus on core feature adoption and system stability requirements. "
                "Proactive engagement by the Technical Account Manager is recommended to address open issues prior to upcoming contract reviews."
            )

        # Talking points requirement
        talking_points = raw_result.get("recommended_talking_points") or raw_result.get("talking_points")
        if not talking_points:
            talking_points = [
                f"Review recent support ticket history with {company} key stakeholders.",
                "Discuss technical resolution progress for open high-severity tickets.",
                "Align on product roadmap enhancements relevant to the customer's active workflow.",
            ]

        return AccountBriefOutput(
            account_id=account_id,
            company=company,
            executive_summary=exec_summary,
            open_risks_and_flagged_issues=verified_risk_objs,
            recommended_talking_points=talking_points,
        )
