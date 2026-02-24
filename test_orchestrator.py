from dotenv import load_dotenv
from models import LimitRequest
from orchestrator import CreditIncreaseDeciderOrchestrator

# Load credentials from .env
load_dotenv()


def run_test(name, data, expected_decision):
    print(f"\n--- {name} ---")
    orchestrator = CreditIncreaseDeciderOrchestrator(data)
    result = orchestrator.run()

    actual_decision = result["decision"]
    
    # Visual summary
    if actual_decision == "APPROVED":
        print("✅ 👍 Credit Increase was approved")
    elif actual_decision == "REJECTED":
        print("❌ 👎 Credit Increase was rejected")
    else:
        print("⏳ 🔎 Credit Increase is pending human review")

    print(f"Final Decision: {actual_decision}")

    match_status = "✅ MATCHED" if actual_decision == expected_decision else "⚠️ MISMATCHED"
    print(f"Comparison: {match_status} (Expected: {expected_decision})")

    print("Audit Trail Summary:")
    for entry in result["audit_trail"]:
        print(f"  [{entry['state']}] {entry['status']}: {entry['logic'][:100]}...")
    return result


def test_music_business():
    """Test where Underwriter likes it but Risk Officer is suspicious (should trigger Human Review)."""
    data = LimitRequest(
        account_id="AC-0003",
        current_limit=5000.0,
        gross_income=60000.0,
        requested_increase=1000.0,
        months_active=18,
        reason="I want to buy high-end musical instruments to start a music teaching business and diversify my income.",
        customer_attributes={"home_owner": False, "is_investor": True},
    )
    return run_test("Test: Music Teaching Business", data, expected_decision="APPROVED")


def test_hard_rejection_vague():
    """Test where both agents find it risky (should be REJECTED)."""
    data = LimitRequest(
        account_id="AC-0003",
        current_limit=5000.0,
        gross_income=60000.0,
        requested_increase=1000.0,
        months_active=18,
        reason="I just need some extra cash for personal stuff. I don't want to say what it's for.",
        customer_attributes={"home_owner": False, "is_investor": True},
    )
    return run_test("Test: Reject Vague Reason", data, expected_decision="REJECTED")


def test_home_office():
    """Test where the request is very standard and safe (should be APPROVED)."""
    data = LimitRequest(
        account_id="AC-0001",
        current_limit=2000.0,
        gross_income=85000.0,
        requested_increase=500.0,
        months_active=24,
        reason="I need to upgrade my home office setup with a new ergonomic desk and chair because I am now working from home 1 day a week for my corporate job.",
        customer_attributes={"home_owner": True, "is_investor": False},
    )
    return run_test("Test: Home Office Upgrade", data, expected_decision="PENDING_HUMAN_REVIEW")


if __name__ == "__main__":
    print("Starting the Credit Increase Decider's Orchestrator Test Suite")
    test_home_office()
    test_music_business()
    test_hard_rejection_vague()
