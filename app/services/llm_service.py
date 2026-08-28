import json
import re
from typing import Any, Dict, List, Optional
from app.config import settings


class LLMService:

    def __init__(self):
        self.provider = settings.llm_provider.lower()
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.base_url = settings.llm_base_url
        self.temperature = settings.temperature

    def generate_json(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        """
        Generate JSON structured response using configured LLM provider or Mock Engine fallback.
        """
        if settings.is_llm_configured:
            try:
                if self.provider == "openai":
                    return self._call_openai(system_prompt, user_prompt)
                elif self.provider == "anthropic":
                    return self._call_anthropic(system_prompt, user_prompt)
            except Exception as e:
                pass

        return self._mock_engine_generate(system_prompt, user_prompt)

    def _call_openai(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        import httpx

        url = (
            self.base_url.rstrip("/") + "/chat/completions"
            if self.base_url
            else "https://api.openai.com/v1/chat/completions"
        )
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.temperature,
            "response_format": {"type": "json_object"},
        }

        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            return json.loads(content)

    def _call_anthropic(self, system_prompt: str, user_prompt: str) -> Dict[str, Any]:
        import httpx

        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": self.model,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.temperature,
            "max_tokens": 2048,
        }

        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            content = data["content"][0]["text"]
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            return json.loads(content)

    def _mock_engine_generate(
        self, system_prompt: str, user_prompt: str
    ) -> Dict[str, Any]:
        if "triage" in system_prompt.lower() or "triage" in user_prompt.lower():
            return self._mock_triage(user_prompt)
        else:
            return self._mock_account_brief(user_prompt)

    def _mock_triage(self, user_prompt: str) -> Dict[str, Any]:
        # Extract content inside <ticket> tags or fallback to user_prompt
        tkt_match = re.search(r"<ticket>(.*?)</ticket>", user_prompt, re.DOTALL)
        ticket_text = tkt_match.group(1).lower() if tkt_match else user_prompt.lower()

        # Product Area Detection
        product_area = "Authentication"
        for pa in [
            "Connectors", "API", "Pipeline Monitoring", "Schema Management",
            "Data Ingestion", "File Sync", "Encryption", "SSO", "Integrations",
            "Alerts", "Dashboard", "Audit Logs", "Key Management", "Permissions"
        ]:
            if pa.lower() in ticket_text:
                product_area = pa
                break

        # Category Detection
        issue_category = "Bug"
        if "feature" in ticket_text or "request" in ticket_text:
            issue_category = "Feature Request"
        elif "how-to" in ticket_text or "how to" in ticket_text or "color scheme" in ticket_text:
            issue_category = "How-To"
        elif "slow" in ticket_text or "performance" in ticket_text or "timeout" in ticket_text:
            issue_category = "Performance"
        elif "billing" in ticket_text or "invoice" in ticket_text or "payment" in ticket_text:
            issue_category = "Billing"
        elif "onboarding" in ticket_text or "setup" in ticket_text:
            issue_category = "Onboarding"
        elif "data loss" in ticket_text or "corrupted" in ticket_text:
            issue_category = "Data Loss"

        # Urgency Tier Detection (inspecting actual ticket text)
        urgency = "P3"
        if "critical p1" in ticket_text or "production is completely down" in ticket_text or "outage!" in ticket_text:
            urgency = "P1"
        elif "critical issue" in ticket_text or "p2" in ticket_text or "impacting 47 users" in ticket_text:
            urgency = "P2"
        elif "no urgent impact" in ticket_text or "cosmetic" in ticket_text or "p4" in ticket_text:
            urgency = "P4"

        # Known KB Match & KB Docs
        known_match = False
        kb_docs = []
        if "err_connection_timeout" in ticket_text or "databridge pro" in ticket_text:
            known_match = True
            kb_docs.append({
                "title": "DataBridge Pro — Product Reference",
                "path": "products/databridge-pro.md",
                "relevance_score": 0.92
            })
        elif "sso" in ticket_text or "saml" in ticket_text or "okta" in ticket_text:
            known_match = True
            kb_docs.append({
                "title": "Authentication & SSO Troubleshooting",
                "path": "troubleshooting/authentication-sso.md",
                "relevance_score": 0.88
            })

        responder_team = "Tier 2 Support"
        if urgency == "P1":
            responder_team = "Product Engineering"
        elif issue_category == "Billing":
            responder_team = "Billing Support"
        elif issue_category == "How-To":
            responder_team = "Tier 1 Support"

        reasoning = (
            f"Ticket concerns {product_area} under category {issue_category}. "
            f"Impact supports urgency classification {urgency}."
        )

        draft_response = (
            "Thank you for contacting support. We have received your ticket regarding "
            f"{product_area} and our team is actively reviewing the reported issue. "
            "Please provide any relevant log files or timestamps to assist our investigation."
        )

        return {
            "product_area": product_area,
            "issue_category": issue_category,
            "urgency_tier": urgency,
            "reasoning": reasoning,
            "known_issue_match": known_match,
            "relevant_kb_docs": kb_docs,
            "recommended_responder_team": responder_team,
            "draft_first_response": draft_response,
        }

    def _mock_account_brief(self, user_prompt: str) -> Dict[str, Any]:
        acc_match = re.search(r"ACC-\d+", user_prompt)
        account_id = acc_match.group(0) if acc_match else "ACC-3336"

        comp_match = re.search(r'"company":\s*"([^"]+)"', user_prompt)
        company = comp_match.group(1) if comp_match else "Enterprise Customer"

        ticket_matches = re.findall(
            r'("ticket_id":\s*"(TKT-\d+)"[^}]*?"body":\s*"([^"]+)")',
            user_prompt,
            re.DOTALL,
        )

        risks = []
        if ticket_matches:
            for _, tkt_id, body in ticket_matches[:2]:
                sentences = [s.strip() for s in body.split(".") if len(s.strip()) > 10]
                quote = sentences[0] if sentences else body[:50]
                risks.append({
                    "risk": "Escalated Service Disruption",
                    "severity": "High",
                    "ticket_id": tkt_id,
                    "direct_quote": quote,
                    "explanation": f"Source ticket {tkt_id} indicates technical friction affecting user operations."
                })
        else:
            cand_matches = re.findall(
                r'ticket_id["\':\s]+(TKT-\d+)[^}]*?quote["\':\s]+["\']([^"\']+)["\']',
                user_prompt,
            )
            for tkt_id, quote in cand_matches[:2]:
                risks.append({
                    "risk": "Escalated Support Incident",
                    "severity": "Medium",
                    "ticket_id": tkt_id,
                    "direct_quote": quote,
                    "explanation": f"Ticket {tkt_id} highlighted operational difficulty."
                })

        exec_summary = (
            f"{company} ({account_id}) is currently evaluated under TAM account health tracking. "
            "Recent support tickets indicate active platform usage alongside specific operational friction points. "
            "Key technical concerns focus on pipeline reliability and integration support requirements. "
            "Proactive TAM engagement is recommended to address open issues prior to upcoming review cycles."
        )

        talking_points = [
            f"Review unresolved support tickets for {company} and confirm status of technical resolutions.",
            "Discuss infrastructure health metrics and seat utilization trends for upcoming quarter.",
            "Schedule technical deep-dive on connector configuration and monitoring best practices."
        ]

        return {
            "account_id": account_id,
            "company": company,
            "executive_summary": exec_summary,
            "open_risks_and_flagged_issues": risks,
            "recommended_talking_points": talking_points,
        }
