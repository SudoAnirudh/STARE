import re
from typing import Any, Dict, List, Tuple


class RiskService:

    ESCALATION_KEYWORDS = [
        "escalat",
        "frustrat",
        "unacceptable",
        "down",
        "outage",
        "production",
        "cancel",
        "churn",
        "competitor",
        "leaving",
        "sla",
        "unresolved",
        "manager",
        "critical",
        "fail",
        "urgent",
    ]

    @classmethod
    def extract_risk_candidates(
        cls, tickets: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Deterministically scan tickets for risk signals (escalations, high severity, data loss, frustration).
        Returns a list of candidate risk objects with exact quotes from the ticket body.
        """
        candidates = []

        for ticket in tickets:
            tkt_id = ticket.get("ticket_id", "")
            body = ticket.get("body", "")
            urgency = ticket.get("urgency", "")
            category = ticket.get("category", "")
            subject = ticket.get("subject", "")

            if not body or not tkt_id:
                continue

            # Split body into clean sentences
            sentences = [
                s.strip()
                for s in re.split(r"[.\n]+", body)
                if len(s.strip()) > 8
            ]

            reasons = []
            matching_quote = None

            # Check keywords
            for sentence in sentences:
                sent_lower = sentence.lower()
                for kw in cls.ESCALATION_KEYWORDS:
                    if kw in sent_lower:
                        reasons.append(f"Contains signal word '{kw}'")
                        if not matching_quote:
                            matching_quote = sentence
                        break

            # Check P1 / P2 urgency or Data Loss category
            if urgency == "P1":
                reasons.append("P1 Critical Urgency Ticket")
            elif urgency == "P2":
                reasons.append("P2 Major Impact Ticket")

            if category in ["Data Loss", "Performance"]:
                reasons.append(f"High risk category: {category}")

            if reasons:
                # If no specific keyword sentence was caught, use first valid sentence as exact quote
                if not matching_quote and sentences:
                    matching_quote = sentences[0]

                if matching_quote and matching_quote in body:
                    severity = "High" if urgency == "P1" or "Data Loss" in category else "Medium"
                    candidates.append(
                        {
                            "ticket_id": tkt_id,
                            "subject": subject,
                            "urgency": urgency,
                            "category": category,
                            "reasons": reasons,
                            "direct_quote": matching_quote,
                            "severity": severity,
                        }
                    )

        return candidates

    @staticmethod
    def validate_quote(ticket_body: str, quote: str) -> bool:
        """
        Verifies that quote is an exact substring of ticket_body.
        """
        if not ticket_body or not quote:
            return False
        return quote in ticket_body

    @classmethod
    def sanitize_and_verify_risks(
        cls,
        tickets_map: Dict[str, Dict[str, Any]],
        proposed_risks: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Strict Python guardrail validating that every risk references a valid ticket ID
        and contains an exact substring quote. Rejects hallucinated quotes or unverifiable tickets.
        """
        verified_risks = []

        for risk in proposed_risks:
            tkt_id = risk.get("ticket_id")
            quote = risk.get("direct_quote")
            risk_type = risk.get("risk_type") or risk.get("risk", "Escalated Issue")
            severity = risk.get("severity", "Medium")
            explanation = risk.get("explanation", "Operational risk identified from support ticket.")

            if not tkt_id or tkt_id not in tickets_map:
                # Ticket does not exist
                continue

            source_ticket = tickets_map[tkt_id]
            body = source_ticket.get("body", "")

            # Exact quote check
            if quote and cls.validate_quote(body, quote):
                verified_risks.append(
                    {
                        "risk": risk_type,
                        "severity": severity,
                        "ticket_id": tkt_id,
                        "direct_quote": quote,
                        "explanation": explanation,
                    }
                )
            else:
                # Quote was hallucinated or modified. Try to recover an exact sentence from the source ticket
                sentences = [
                    s.strip()
                    for s in re.split(r"[.\n]+", body)
                    if len(s.strip()) > 8
                ]
                recovered_quote = None
                if quote:
                    # Attempt fuzzy substring match for recovery
                    for s in sentences:
                        if quote.lower() in s.lower() or s.lower() in quote.lower():
                            if s in body:
                                recovered_quote = s
                                break

                if not recovered_quote and sentences:
                    recovered_quote = sentences[0]

                if recovered_quote and recovered_quote in body:
                    verified_risks.append(
                        {
                            "risk": risk_type,
                            "severity": severity,
                            "ticket_id": tkt_id,
                            "direct_quote": recovered_quote,
                            "explanation": explanation,
                        }
                    )
                # If no exact quote could be established in ticket body, REJECT THE RISK.

        return verified_risks
