# Credit Decision Certificate: {{ cert_id }}

This is a RESTRICTED document and should not be shared with
the customer in its entirety.

Only the **Customer Communication** section should be extracted and
sent to the customer.

## **Final Decision: {{ result }}**

**Account ID:** `{{ data.account_id }}`  
**Date:** {{ timestamp }}

## Customer Communication
{{ final_explanation or 'N/A' }}

## Internal Audit Trail
| Timestamp | State | Status | Logic/Reasoning |
| :--- | :--- | :--- | :--- |
{% for entry in audit_log -%}
| {{ entry.timestamp }} | {{ entry.state }} | {{ entry.status }} | {{ entry.logic }} |
{% endfor %}

## Policy Compliance
{% for entry in audit_log -%}
{% if entry.citation -%}
- **Citation:** {{ entry.citation }}
{% endif -%}
{% endfor %}
