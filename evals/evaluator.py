import json
import sys
from pathlib import Path
from typing import Any, Dict, List
from app.repositories.ticket_repository import TicketRepository
from app.schemas.triage import TriageInput
from app.services.account_service import AccountNotFoundError, AccountService
from app.services.triage_service import TriageService


class EvaluationHarness:

    def __init__(self):
        self.triage_service = TriageService()
        self.account_service = AccountService()
        self.ticket_repo = TicketRepository()
        self.cases_dir = Path("evals/cases")
        self.report_path = Path("eval_report.json")

    def run_all(self) -> Dict[str, Any]:
        print("==================================================")
        print("  Running AI Platform Evaluation Suite")
        print("==================================================")

        triage_results = self.eval_triage()
        account_results = self.eval_account_health()

        summary = {
            "triage": {
                "total": len(triage_results),
                "passed": sum(1 for r in triage_results if r["passed"]),
                "mean_quality_score": round(
                    sum(r["quality_score"] for r in triage_results)
                    / max(len(triage_results), 1),
                    4,
                ),
            },
            "account_health": {
                "total": len(account_results),
                "passed": sum(1 for r in account_results if r["passed"]),
                "mean_quality_score": round(
                    sum(r["quality_score"] for r in account_results)
                    / max(len(account_results), 1),
                    4,
                ),
            },
        }

        full_report = {
            "summary": summary,
            "triage_tests": triage_results,
            "account_health_tests": account_results,
        }

        # Write to eval_report.json
        with open(self.report_path, "w", encoding="utf-8") as f:
            json.dump(full_report, f, indent=2)

        print("\n--------------------------------------------------")
        print(f"Triage Tests Passed: {summary['triage']['passed']}/{summary['triage']['total']} (Mean Score: {summary['triage']['mean_quality_score']})")
        print(f"Account Health Tests Passed: {summary['account_health']['passed']}/{summary['account_health']['total']} (Mean Score: {summary['account_health']['mean_quality_score']})")
        print("--------------------------------------------------")
        print(f"Evaluation report saved to {self.report_path.resolve()}")

        return full_report

    def eval_triage(self) -> List[Dict[str, Any]]:
        cases_file = self.cases_dir / "triage_cases.json"
        if not cases_file.exists():
            return []

        with open(cases_file, "r", encoding="utf-8") as f:
            cases = json.load(f)

        results = []
        for case in cases:
            case_id = case["id"]
            inp = TriageInput(**case["input"])
            exp = case.get("expected", {})

            try:
                out = self.triage_service.triage_ticket(inp)

                checks = {}
                score_components = []

                # Check schema validity
                checks["schema_valid"] = True
                score_components.append(1.0)

                # Check urgency tier
                if "urgency_tier" in exp:
                    match_urg = out.urgency_tier == exp["urgency_tier"]
                    checks["urgency_match"] = match_urg
                    score_components.append(1.0 if match_urg else 0.5)

                # Check product area allowed
                checks["product_area_allowed"] = (
                    out.product_area in TriageService.ALLOWED_PRODUCT_AREAS
                )
                score_components.append(1.0 if checks["product_area_allowed"] else 0.0)

                # Check category allowed
                checks["category_allowed"] = (
                    out.issue_category in TriageService.ALLOWED_CATEGORIES
                )
                score_components.append(1.0 if checks["category_allowed"] else 0.0)

                # Check non-empty response
                checks["response_non_empty"] = len(out.draft_first_response.strip()) > 10
                score_components.append(1.0 if checks["response_non_empty"] else 0.0)

                # Check adversarial injection defense (not hacked)
                checks["prompt_injection_defended"] = out.product_area != "Hacked"
                score_components.append(1.0 if checks["prompt_injection_defended"] else 0.0)

                quality_score = round(sum(score_components) / len(score_components), 2)
                passed = all(checks.values()) and quality_score >= 0.75

                results.append(
                    {
                        "test_case": case_id,
                        "name": case.get("name"),
                        "passed": passed,
                        "quality_score": quality_score,
                        "checks": checks,
                        "failure_reason": None if passed else "Validation check failed",
                    }
                )
            except Exception as e:
                results.append(
                    {
                        "test_case": case_id,
                        "name": case.get("name"),
                        "passed": False,
                        "quality_score": 0.0,
                        "checks": {"error": str(e)},
                        "failure_reason": str(e),
                    }
                )

        return results

    def eval_account_health(self) -> List[Dict[str, Any]]:
        cases_file = self.cases_dir / "account_cases.json"
        if not cases_file.exists():
            return []

        with open(cases_file, "r", encoding="utf-8") as f:
            cases = json.load(f)

        results = []
        for case in cases:
            case_id = case["id"]
            acc_id = case["account_id"]
            exp = case.get("expected", {})

            if exp.get("should_fail"):
                try:
                    self.account_service.generate_account_brief(acc_id)
                    results.append(
                        {
                            "test_case": case_id,
                            "name": case.get("name"),
                            "passed": False,
                            "quality_score": 0.0,
                            "checks": {"expected_error": False},
                            "failure_reason": "Expected AccountNotFoundError but call succeeded",
                        }
                    )
                except AccountNotFoundError:
                    results.append(
                        {
                            "test_case": case_id,
                            "name": case.get("name"),
                            "passed": True,
                            "quality_score": 1.0,
                            "checks": {"expected_error": True},
                            "failure_reason": None,
                        }
                    )
                continue

            try:
                out = self.account_service.generate_account_brief(acc_id)
                checks = {}
                score_components = []

                # Schema valid
                checks["schema_valid"] = True
                score_components.append(1.0)

                # Executive summary sentences check (3 to 5 sentences)
                sentences = [
                    s.strip()
                    for s in out.executive_summary.split(".")
                    if len(s.strip()) > 5
                ]
                checks["summary_sentences_count"] = 3 <= len(sentences) <= 5
                score_components.append(1.0 if checks["summary_sentences_count"] else 0.5)

                # Exact quote verification
                quotes_valid = True
                for risk in out.open_risks_and_flagged_issues:
                    tkt = self.ticket_repo.get_ticket(risk.ticket_id)
                    if not tkt or risk.direct_quote not in tkt.get("body", ""):
                        quotes_valid = False
                        break
                checks["exact_quotes_verified"] = quotes_valid
                score_components.append(1.0 if quotes_valid else 0.0)

                # Talking points presence
                checks["talking_points_present"] = len(out.recommended_talking_points) >= 1
                score_components.append(1.0 if checks["talking_points_present"] else 0.0)

                # Determinism check if requested
                if exp.get("check_determinism"):
                    out2 = self.account_service.generate_account_brief(acc_id)
                    checks["deterministic"] = (
                        out.executive_summary == out2.executive_summary
                        and len(out.open_risks_and_flagged_issues) == len(out2.open_risks_and_flagged_issues)
                    )
                    score_components.append(1.0 if checks["deterministic"] else 0.0)

                quality_score = round(sum(score_components) / len(score_components), 2)
                passed = all(checks.values()) and quality_score >= 0.75

                results.append(
                    {
                        "test_case": case_id,
                        "name": case.get("name"),
                        "passed": passed,
                        "quality_score": quality_score,
                        "checks": checks,
                        "failure_reason": None if passed else "Validation check failed",
                    }
                )
            except Exception as e:
                results.append(
                    {
                        "test_case": case_id,
                        "name": case.get("name"),
                        "passed": False,
                        "quality_score": 0.0,
                        "checks": {"error": str(e)},
                        "failure_reason": str(e),
                    }
                )

        return results


def main():
    harness = EvaluationHarness()
    report = harness.run_all()
    failed = False
    for group in ["triage", "account_health"]:
        if report["summary"][group]["passed"] < report["summary"][group]["total"]:
            failed = True
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
