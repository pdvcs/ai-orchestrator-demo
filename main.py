import json
from fastapi import FastAPI, HTTPException, Response
from models import EvaluateRequest, LimitRequest
from orchestrator import CreditIncreaseDeciderOrchestrator

app = FastAPI(title="Credit Increase Decider AI Orchestrator")


@app.post("/evaluate")
async def evaluate_limit(request: EvaluateRequest):
    # Lookup customer data from the mock database
    try:
        with open("customers.json", "r") as f:
            db = json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Customer database (customers.json) not found.")

    cust_data = db.get(request.customer_id)
    if not cust_data:
        raise HTTPException(status_code=404, detail=f"Customer {request.customer_id} not found.")

    # Hydrate the internal data model with fetched customer details
    full_data = LimitRequest(
        account_id=request.customer_id,
        current_limit=cust_data["current_limit"],
        gross_income=cust_data["gross_income"],
        requested_increase=request.requested_increase,
        months_active=cust_data["months_active"],
        reason=request.reason,
        customer_attributes=cust_data.get("customer_attributes", {}),
    )

    # Initialize and run the multi-agent state machine
    orchestrator = CreditIncreaseDeciderOrchestrator(full_data)
    result = orchestrator.run()

    # Return pretty-printed JSON for better terminal visibility
    return Response(content=json.dumps(result, indent=2), media_type="application/json")


if __name__ == "__main__":
    import uvicorn

    print("Starting the Credit Increase Decider server on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
