Dear Customer,

{% if result == "APPROVED" -%}
We are pleased to inform you that your request for a credit limit increase on account {{ data.account_id }} has been approved.

Your new credit limit will be reflecting in your account within the next 24-48 hours. This decision was based on your positive account history and current financial profile.
{% elif result == "REJECTED" -%}
Thank you for your interest in a credit limit increase for account {{ data.account_id }}. After careful review, we are unable to approve your request at this time.

We encourage you to continue maintaining your account in good standing and you may apply for a review again in 6 months.
{% elif result == "PENDING_HUMAN_REVIEW" -%}
Your request for a credit limit increase on account {{ data.account_id }} has been received and is currently undergoing additional review by our specialist team.

We aim to provide you with a final decision within 3-5 business days. No further action is required from you at this time.
{% else -%}
Your request for a credit limit increase on account {{ data.account_id }} is currently being processed. We will notify you once a final decision has been reached.
{% endif %}

Thank you for choosing our banking services.

Sincerely,
The Credit Services Team
