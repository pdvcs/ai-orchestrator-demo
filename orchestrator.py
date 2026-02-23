import json
import datetime
import os
from typing import Dict
from jinja2 import Environment, FileSystemLoader
from google.genai import types
from config import client, GEMINI_MODEL, POLICY_DB
from prompts import AUDITOR_SYSTEM_PROMPT, UNDERWRITER_SYSTEM_PROMPT, RISK_OFFICER_SYSTEM_PROMPT
from models import LimitRequest

template_env = Environment(loader=FileSystemLoader("templates"))


class CreditIncreaseDeciderOrchestrator:
    def __init__(self, data: LimitRequest):
        self.data = data
        self.audit_log = []
        self.state = "INITIAL_VALIDATION"
        self.final_explanation = ""

    def add_log(self, status: str, logic: str, meta: Dict = None):
        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "state": self.state,
            "status": status,
            "logic": logic,
        }
        if meta:
            entry.update(meta)
        self.audit_log.append(entry)

    def run(self):
        # state: deterministic rules
        if not self._passes_hard_rules():
            self._generate_letter("REJECTED")
            return self._finalize("REJECTED")

        total_requested = self.data.current_limit + self.data.requested_increase

        # state: policy check (a 'fake' rag)
        self.state = "POLICY_COMPLIANCE"
        policy_response = self._call_gemini_json(
            AUDITOR_SYSTEM_PROMPT.format(
                user_reason=self.data.reason,
                request_amount=total_requested,
                gross_income=self.data.gross_income,
                customer_attributes=json.dumps(self.data.customer_attributes, indent=2),
                policy_snippets=json.dumps(POLICY_DB, indent=2),
            )
        )
        self.add_log(
            policy_response["compliance_status"],
            f"Policy {policy_response['relevant_policy_id']}: {policy_response['violation_details']}",
            {"citation": policy_response["citation"]},
        )
        if policy_response["compliance_status"] == "NON_COMPLIANT":
            self._generate_letter("REJECTED")
            return self._finalize("REJECTED")

        # state: underwriter agent
        self.state = "UNDERWRITER_REASONING"
        underwriter_response = self._call_gemini_json(
            UNDERWRITER_SYSTEM_PROMPT.format(
                current=self.data.current_limit, requested=total_requested, reason=self.data.reason
            )
        )
        self.add_log(underwriter_response["assessment"], underwriter_response["internal_reasoning"])

        # state: risk officer audit
        self.state = "RISK_OFFICER_AUDIT"
        risk_officer_response = self._call_gemini_json(
            RISK_OFFICER_SYSTEM_PROMPT.format(
                reason=self.data.reason,
                decision=underwriter_response["assessment"],
                reasoning=underwriter_response["internal_reasoning"],
            )
        )
        self.add_log(risk_officer_response["verdict"], risk_officer_response["critique"])

        # decide if we need a human in the loop
        confidence = risk_officer_response.get("confidence_score", 0)
        verdict = risk_officer_response.get("verdict", "DISAGREE")

        if verdict == "DISAGREE" and underwriter_response["assessment"] == "PASS":
            # The risk officer found a hole in the positive assessment
            if confidence > 0.8:
                final_result = "REJECTED"
                self.add_log("REJECTED", f"Risk Officer overruled Underwriter with high confidence ({confidence:.2f}).")
            else:
                final_result = "PENDING_HUMAN_REVIEW"
                self.add_log("PENDING", "Risk Officer disagreement triggered human review.")
        elif confidence < 0.5:
            final_result = "REJECTED"
            self.add_log("REJECTED", "Automatic rejection due to low overall system confidence.")
        elif 0.5 <= confidence <= 0.8:
            final_result = "PENDING_HUMAN_REVIEW"
            self.add_log("PENDING", "Request routed for manual review (Confidence between 0.5 and 0.8).")
        else:
            final_result = "APPROVED" if underwriter_response["assessment"] == "PASS" else "REJECTED"
            self.add_log(final_result, f"Final decision reached with high confidence ({confidence:.2f}).")

        # state: explain (generate audit trail + customer comms)
        self._generate_letter(final_result)

        return self._finalize(final_result)

    def _generate_letter(self, result: str):
        self.state = "EXPLAIN"
        letter_template = template_env.get_template("customer_letter.md")
        self.final_explanation = letter_template.render(
            result=result,
            data=self.data,
            audit_log=self.audit_log
        )
        self.add_log("COMPLETED", f"Audit trail and customer letter ({result}) generated")

    def _passes_hard_rules(self) -> bool:
        increase_pct = self.data.requested_increase / self.data.current_limit
        if increase_pct > 0.5:
            self.add_log("FAIL", f"Requested increase ({increase_pct:.1%}) exceeds 50% max limit.")
            return False
        if self.data.months_active < 6:
            self.add_log("FAIL", "Account age ( < 6 months) violates core bank policy.")
            return False
        self.add_log("PASS", "Mathematical and tenure guardrails cleared.")
        return True

    def _call_gemini_json(self, prompt: str) -> Dict:
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            print(f"🤖 Received Gemini's response for {self.state}")
            return json.loads(response.text)
        except Exception as e:
            print(f"❌ JSON Error from Gemini: {str(e)}")
            return {
                "assessment": "FAIL",
                "verdict": "DISAGREE",
                "internal_reasoning": f"AI Error: {str(e)}",
                "compliance_status": "NON_COMPLIANT",
                "relevant_policy_id": "ERROR",
                "violation_details": "System Error",
                "critique": "Error",
                "confidence_score": 0,
                "citation": "N/A",
            }

    def _call_gemini_text(self, prompt: str) -> str:
        try:
            response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
            return response.text
        except Exception as e:
            return f"Error generating explanation: {str(e)}"

    def _finalize(self, result: str):
        # Generate the .md certificate file using Jinja2 template
        cert_id = datetime.datetime.now().strftime("%y%m%d-%H%M%S")
        cert_name = f"audit_{self.data.account_id}_{cert_id}.md"

        # Ensure audit directory exists
        os.makedirs("audit", exist_ok=True)
        cert_path = os.path.join("audit", cert_name)

        template = template_env.get_template("certificate_template.md")
        rendered_content = template.render(
            cert_id=cert_id,
            result=result,
            data=self.data,
            timestamp=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            final_explanation=self.final_explanation,
            audit_log=self.audit_log,
        )

        with open(cert_path, "w") as f:
            f.write(rendered_content)

        return {
            "account_id": self.data.account_id,
            "decision": result,
            "certificate_generated": cert_path,
            "audit_trail": self.audit_log,
            "customer_letter": self.final_explanation,
        }
