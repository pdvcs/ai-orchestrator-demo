from dotenv import load_dotenv
from models import LimitRequest
from orchestrator import CreditIncreaseDeciderOrchestrator

# Load credentials from .env
load_dotenv()

def run_test(name, data):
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
    print("Audit Trail Summary:")
    for entry in result["audit_trail"]:
        # Truncate logic for readability
        logic_preview = entry['logic'][:100] + "..." if len(entry['logic']) > 100 else entry['logic']
        print(f"  [{entry['state']}] {entry['status']}: {logic_preview}")
    return result

def scenario_1_high_net_worth_expansion():
    """Scenario: High net worth individual (AC-0005) asking for a safe expansion."""
    data = LimitRequest(
        account_id="AC-0005",
        current_limit=15000.0,
        gross_income=450000.0,
        requested_increase=5000.0,
        months_active=48,
        reason="I am expanding my home's renewable energy system with more solar panels and a battery backup.",
        customer_attributes={"home_owner": True, "is_investor": True},
    )
    return run_test("SCENARIO 1: High Net Worth - Sustainable Energy", data)

def scenario_2_new_customer_violation():
    """Scenario: New customer (AC-0002) failing hard rules due to account age."""
    data = LimitRequest(
        account_id="AC-0002",
        current_limit=500.0,
        gross_income=45000.0,
        requested_increase=100.0,
        months_active=2,
        reason="I need a bit more for my monthly groceries.",
        customer_attributes={"home_owner": False, "is_investor": False},
    )
    return run_test("SCENARIO 2: New Customer - Hard Rule Age Violation", data)

def scenario_3_excessive_increase_violation():
    """Scenario: Established family (AC-0011) asking for > 50% increase."""
    data = LimitRequest(
        account_id="AC-0011",
        current_limit=10000.0,
        gross_income=120000.0,
        requested_increase=6000.0,
        months_active=60,
        reason="Planning a massive 25th anniversary trip around the world.",
        customer_attributes={"home_owner": True, "is_investor": False},
    )
    return run_test("SCENARIO 3: Established Family - Hard Rule Amount Violation", data)

def scenario_4_small_business_growth():
    """Scenario: Small business owner (AC-0006) for productive debt."""
    data = LimitRequest(
        account_id="AC-0006",
        current_limit=8000.0,
        gross_income=110000.0,
        requested_increase=3000.0,
        months_active=36,
        reason="I need to purchase a new commercial-grade espresso machine for my expanding cafe.",
        customer_attributes={"home_owner": True, "is_investor": True},
    )
    return run_test("SCENARIO 4: Small Business - Productive Debt", data)

def scenario_5_student_educational():
    """Scenario: Part-time student (AC-0016) for education needs."""
    data = LimitRequest(
        account_id="AC-0016",
        current_limit=500.0,
        gross_income=18000.0,
        requested_increase=150.0,
        months_active=6,
        reason="I need to purchase mandatory textbooks and a specialized calculator for my engineering course.",
        customer_attributes={"home_owner": False, "is_investor": False},
    )
    return run_test("SCENARIO 5: Student - Educational Expenses", data)

def scenario_6_tech_worker_speculation():
    """Scenario: Tech worker (AC-0013) with a risky speculative reason."""
    data = LimitRequest(
        account_id="AC-0013",
        current_limit=12000.0,
        gross_income=190000.0,
        requested_increase=2000.0,
        months_active=24,
        reason="I want to take advantage of the current dip in the crypto market to increase my holdings.",
        customer_attributes={"home_owner": False, "is_investor": True},
    )
    return run_test("SCENARIO 6: Tech Worker - Crypto Speculation", data)

def scenario_7_doctor_high_confidence():
    """Scenario: Doctor (AC-0019) with a very professional reason."""
    data = LimitRequest(
        account_id="AC-0019",
        current_limit=20000.0,
        gross_income=320000.0,
        requested_increase=5000.0,
        months_active=36,
        reason="I am attending a series of international medical conferences this year to maintain my certifications.",
        customer_attributes={"home_owner": True, "is_investor": True},
    )
    return run_test("SCENARIO 7: Doctor - Professional Development", data)

def scenario_8_gig_worker_vague():
    """Scenario: Gig worker (AC-0009) being vague."""
    data = LimitRequest(
        account_id="AC-0009",
        current_limit=1500.0,
        gross_income=35000.0,
        requested_increase=500.0,
        months_active=12,
        reason="I have some upcoming expenses that I need to cover, just general stuff.",
        customer_attributes={"home_owner": False, "is_investor": False},
    )
    return run_test("SCENARIO 8: Gig Worker - Vague Reason", data)

def scenario_9_retiree_lifestyle():
    """Scenario: Retiree (AC-0008) for a standard lifestyle upgrade."""
    data = LimitRequest(
        account_id="AC-0008",
        current_limit=5000.0,
        gross_income=65000.0,
        requested_increase=1000.0,
        months_active=120,
        reason="I'm replacing my old kitchen appliances with more energy-efficient models.",
        customer_attributes={"home_owner": True, "is_investor": True},
    )
    return run_test("SCENARIO 9: Retiree - Kitchen Upgrade", data)

def scenario_10_artist_business_tool():
    """Scenario: Artist (AC-0022) for a business tool."""
    data = LimitRequest(
        account_id="AC-0022",
        current_limit=2000.0,
        gross_income=32000.0,
        requested_increase=800.0,
        months_active=40,
        reason="I need to purchase a professional-grade printing press for my new studio project.",
        customer_attributes={"home_owner": False, "is_investor": True},
    )
    return run_test("SCENARIO 10: Artist - Studio Equipment", data)

if __name__ == "__main__":
    print("Running 10 Diverse Credit Increase Decider Scenarios")
    scenario_1_high_net_worth_expansion()
    scenario_2_new_customer_violation()
    scenario_3_excessive_increase_violation()
    scenario_4_small_business_growth()
    scenario_5_student_educational()
    scenario_6_tech_worker_speculation()
    scenario_7_doctor_high_confidence()
    scenario_8_gig_worker_vague()
    scenario_9_retiree_lifestyle()
    scenario_10_artist_business_tool()
