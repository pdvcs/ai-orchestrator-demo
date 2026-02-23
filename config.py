import os
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env
load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
GEMINI_MODEL = "models/gemini-2.5-flash"

POLICY_DB = {
    "POL-101": "Total credit limit across all products cannot exceed 25% of annual gross income.",
    "POL-202": "Requests for 'Debt Consolidation' require manual review if the amount is > $5,000.",
    "POL-303": "Home improvement loans require a confirmed property ownership flag.",
}
