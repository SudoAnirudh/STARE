import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from app.config import settings
from app.schemas.triage import KBMatch, TriageInput, TriageOutput
from app.services.llm_service import LLMService
from app.services.retrieval_service import RetrievalService


class TriageService:

    ALLOWED_PRODUCT_AREAS = [
        "API",
        "Actions",
        "Alerts",
        "Audit Logs",
        "Authentication",
        "Bandwidth Limits",
        "Conflict Resolution",
        "Connectors",
        "Dashboard",
        "Data Ingestion",
        "Data Sources",
        "Encryption",
        "Error Handling",
        "Exports",
        "File Sync",
        "Integrations",
        "Key Management",
        "Permissions",
        "Pipeline Monitoring",
        "Reports",
        "SSO",
        "Scheduling",
        "Schema Management",
        "Templates",
        "Triggers",
    ]

    ALLOWED_CATEGORIES = [
        "Billing",
        "Bug",
        "Data Loss",
        "Feature Request",
        "How-To",
        "Integration",
        "Onboarding",
        "Performance",
    ]

    ALLOWED_URGENCIES = ["P1", "P2", "P3", "P4"]

    ALLOWED_RESPONDER_TEAMS = [
        "Tier 1 Support",
        "Tier 2 Support",
        "Tier 3 Support",
        "Billing Support",
        "Integrations Team",
        "Product Engineering",
        "Security Operations",
    ]

    def __init__(
        self,
        retrieval_service: Optional[RetrievalService] = None,
        llm_service: Optional[LLMService] = None,
    ):
        self.retrieval_service = retrieval_service or RetrievalService()
        self.llm_service = llm_service or LLMService()
        self.prompt_dir = Path("app/prompts/triage")
        self._load_prompts()

    def _load_prompts(self) -> None:
        sys_file = self.prompt_dir / "system_v1.txt"
        usr_file = self.prompt_dir / "user_v1.txt"

        if sys_file.exists():
            self.system_prompt_template = sys_file.read_text(encoding="utf-8")
        else:
            self.system_prompt_template = "You are a technical support triage assistant."

        if usr_file.exists():
            self.user_prompt_template = usr_file.read_text(encoding="utf-8")
        else:
            self.user_prompt_template = "Ticket:\nSubject: {subject}\nBody: {body}"

    def triage_ticket(self, ticket: TriageInput) -> TriageOutput:
        query = f"{ticket.subject}\n{ticket.body}"
        retrieved_chunks = self.retrieval_service.retrieve(query, top_k=settings.top_k)

        # Format retrieved KB evidence
        kb_evidence_formatted = ""
        if retrieved_chunks:
            for idx, c in enumerate(retrieved_chunks, 1):
                kb_evidence_formatted += (
                    f"[{idx}] Document: {c['title']} (Path: {c['path']})\n"
                    f"Heading: {c['heading']}\n"
                    f"Content:\n{c['content']}\n\n"
                )
        else:
            kb_evidence_formatted = "No relevant knowledge base evidence found."

        user_prompt = self.user_prompt_template.format(
            subject=ticket.subject,
            body=ticket.body,
            retrieved_kb_chunks=kb_evidence_formatted,
            product_areas=", ".join(self.ALLOWED_PRODUCT_AREAS),
            issue_categories=", ".join(self.ALLOWED_CATEGORIES),
            responder_teams=", ".join(self.ALLOWED_RESPONDER_TEAMS),
        )

        raw_result = self.llm_service.generate_json(
            self.system_prompt_template, user_prompt
        )

        return self._post_process_and_validate(raw_result, retrieved_chunks)

    def _post_process_and_validate(
        self, raw_result: Dict[str, Any], retrieved_chunks: List[Dict[str, Any]]
    ) -> TriageOutput:
        # Enforce product area allowed label
        prod_area = raw_result.get("product_area", "Authentication")
        if prod_area not in self.ALLOWED_PRODUCT_AREAS:
            # Match nearest or default
            matched = False
            for pa in self.ALLOWED_PRODUCT_AREAS:
                if pa.lower() in str(prod_area).lower():
                    prod_area = pa
                    matched = True
                    break
            if not matched:
                prod_area = "Authentication"

        # Enforce category allowed label
        category = raw_result.get("issue_category", "Bug")
        if category not in self.ALLOWED_CATEGORIES:
            matched = False
            for cat in self.ALLOWED_CATEGORIES:
                if cat.lower() in str(category).lower():
                    category = cat
                    matched = True
                    break
            if not matched:
                category = "Bug"

        # Enforce urgency allowed label
        urgency = raw_result.get("urgency_tier", "P3")
        if urgency not in self.ALLOWED_URGENCIES:
            urgency = "P3"

        # Enforce responder team
        team = raw_result.get("recommended_responder_team", "Tier 2 Support")
        if team not in self.ALLOWED_RESPONDER_TEAMS:
            matched = False
            for t in self.ALLOWED_RESPONDER_TEAMS:
                if t.lower() in str(team).lower():
                    team = t
                    matched = True
                    break
            if not matched:
                team = "Tier 2 Support"

        # Known KB match guardrail
        known_match = bool(raw_result.get("known_issue_match", False))
        kb_matches = []

        if known_match and retrieved_chunks:
            for c in retrieved_chunks[:2]:
                kb_matches.append(
                    KBMatch(
                        title=c["title"],
                        path=c["path"],
                        relevance_score=c.get("relevance_score", 0.0),
                    )
                )

        if not kb_matches:
            known_match = False

        reasoning = raw_result.get(
            "reasoning",
            f"Classification based on symptom analysis ({prod_area}, {category}, {urgency}).",
        )

        draft_resp = raw_result.get(
            "draft_first_response",
            "Thank you for contacting support. We have received your ticket and are investigating.",
        )

        return TriageOutput(
            product_area=prod_area,
            issue_category=category,
            urgency_tier=urgency,
            reasoning=reasoning,
            known_issue_match=known_match,
            relevant_kb_docs=kb_matches,
            recommended_responder_team=team,
            draft_first_response=draft_resp,
        )
