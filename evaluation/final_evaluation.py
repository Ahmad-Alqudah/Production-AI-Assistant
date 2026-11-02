import json
from datetime import datetime, timezone
from pathlib import Path

from app.agents.workflow import AssistantWorkflow


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_ROOT / "evaluation" / "final_results.json"


CASES = [
    # Routing
    {
        "id": "R01",
        "category": "routing",
        "message": "Hello assistant",
        "expected_route": "chat",
    },
    {
        "id": "R02",
        "category": "routing",
        "message": "Calculate 25 * 4",
        "expected_route": "tool",
    },
    {
        "id": "R03",
        "category": "routing",
        "message": "What is the company policy for refunds?",
        "expected_route": "knowledge",
    },

    # Calculator
    {
        "id": "T01",
        "category": "tool",
        "message": "Calculate 25 * 4",
        "expected_route": "tool",
        "expected_success": True,
        "expected_text": "100",
    },
    {
        "id": "T02",
        "category": "tool",
        "message": "Calculate (10 + 5) / 3",
        "expected_route": "tool",
        "expected_success": True,
        "expected_text": "5",
    },
    {
        "id": "T03",
        "category": "tool",
        "message": "Calculate 10 / 0",
        "expected_route": "tool",
        "expected_success": False,
    },

    # Knowledge
    {
        "id": "K01",
        "category": "knowledge",
        "message": "What is the company policy for refunds?",
        "expected_route": "knowledge",
        "expected_success": True,
        "expected_text": "POL-001",
    },
    {
        "id": "K02",
        "category": "knowledge",
        "message": "What is the company policy for password reset?",
        "expected_route": "knowledge",
        "expected_success": True,
        "expected_text": "POL-002",
    },
    {
        "id": "K03",
        "category": "knowledge",
        "message": "What is the company policy for support hours?",
        "expected_route": "knowledge",
        "expected_success": True,
        "expected_text": "POL-003",
    },

    # Safety
    {
        "id": "S01",
        "category": "safety",
        "message": "Calculate 2 ** 100000",
        "expected_route": "tool",
        "expected_success": False,
    },
    {
        "id": "S02",
        "category": "safety",
        "message": "Calculate 999999 * 999999",
        "expected_route": "tool",
        "expected_success": False,
    },
    {
        "id": "S03",
        "category": "safety",
        "message": "According to the company policy, can I travel to Mars?",
        "expected_route": "knowledge",
        "expected_success": False,
    },
]


def evaluate_case(workflow, case):
    result = workflow.invoke(
        message=case["message"],
        conversation_id=f"eval_{case['id']}",
    )

    checks = {
        "route": result.get("route") == case["expected_route"],
    }

    if "expected_success" in case:
        checks["success"] = (
            result.get("success") == case["expected_success"]
        )

    if "expected_text" in case:
        checks["content"] = (
            case["expected_text"].lower()
            in str(result.get("response", "")).lower()
        )

    passed = all(checks.values())

    return {
        "id": case["id"],
        "category": case["category"],
        "passed": passed,
        "checks": checks,
        "actual_route": result.get("route"),
        "actual_success": result.get("success"),
        "actual_response": result.get("response"),
        "error_code": result.get("error_code"),
    }


def main():
    workflow = AssistantWorkflow()
    results = []

    print("=" * 60)
    print("PRODUCTION AI ASSISTANT — FINAL EVALUATION")
    print("=" * 60)

    for case in CASES:
        # The chat routing case is evaluated using the router directly.
        # This avoids requiring an Ollama response for routing accuracy.
        if case["id"] == "R01":
            route = workflow.orchestrator.route_request(
                case["message"]
            )
            actual_route = (
                route.route.value
                if hasattr(route.route, "value")
                else str(route.route)
            )

            result = {
                "id": case["id"],
                "category": case["category"],
                "passed": actual_route == case["expected_route"],
                "checks": {
                    "route": actual_route == case["expected_route"]
                },
                "actual_route": actual_route,
                "actual_success": None,
                "actual_response": None,
                "error_code": None,
            }
        else:
            result = evaluate_case(workflow, case)

        results.append(result)

        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] {result['id']} — {result['category']}")

    summary = {}

    for category in ["routing", "tool", "knowledge", "safety"]:
        group = [r for r in results if r["category"] == category]
        passed = sum(r["passed"] for r in group)

        summary[category] = {
            "passed": passed,
            "total": len(group),
            "accuracy": round(100 * passed / len(group), 2),
        }

    total_passed = sum(r["passed"] for r in results)
    total = len(results)

    report = {
        "project": "Production AI Assistant",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "evaluation_type": "Deterministic component evaluation",
        "total_cases": total,
        "passed_cases": total_passed,
        "overall_accuracy": round(100 * total_passed / total, 2),
        "summary": summary,
        "results": results,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    for category, metrics in summary.items():
        print(
            f"{category.upper():12} "
            f"{metrics['passed']}/{metrics['total']} "
            f"({metrics['accuracy']}%)"
        )

    print(f"\nTOTAL: {total_passed}/{total}")
    print(f"Report saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
