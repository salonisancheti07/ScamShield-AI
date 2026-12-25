# India-Style Synthetic Evaluation Dataset Authoring Guide

Write at least 100 fictional messages in `backend/data/synthetic/india_synthetic_template.csv`.
Keep these messages out of all training and threshold-selection processes.

## Required columns

- `message_id`: unique identifier such as `IND-001`.
- `message`: one invented message; do not include real personal data.
- `binary_label`: `0` for legitimate or `1` for scam.
- `scam_category`: use a supported category or `unknown`.
- `language`: `english`, `hinglish`, or `other`.
- `message_type`: `sms`, `whatsapp`, `bank_notification`, `otp`, `delivery`, or `normal`.
- `adversarial_type`: `none`, `unicode`, `spacing`, `zero_width`, `capitalization`, `misspelling`, `hinglish`, or `obfuscated_link`.

## Balanced coverage plan

Target 50 legitimate and 50 scam messages, then add more as needed:

The validator requires both labels and at least one legitimate bank notification and one legitimate OTP example.

### Legitimate examples

- Genuine-style bank debit/credit notifications with neutral wording.
- OTP messages that clearly warn about never sharing the OTP.
- Delivery updates that do not request payment or credential entry.
- Normal family, work, school, and business communication.
- Legitimate messages containing words such as `KYC`, `OTP`, `bank`, or `refund`.

### Scam examples

- KYC account-suspension messages.
- OTP or PIN theft requests.
- UPI payment and collect-request fraud.
- Lottery/reward claims.
- Fake jobs or internships.
- Refund or cashback claims.
- Investment or guaranteed-return claims.
- Bank impersonation.
- Delivery-fee or package-redelivery scams.

## Authoring rules

- Use fictional names, placeholder account numbers, and reserved example domains such as `example.com`.
- Do not copy real customer alerts, public URLs, or identifiable sender numbers.
- Apply adversarial transformations only when the meaning and label remain unchanged.
- Avoid accidentally creating duplicate or near-duplicate rows.
- Clearly separate a real OTP sender notice from a request asking the recipient to share an OTP.
- Record uncertainty; `unknown` is preferable when a message is genuinely ambiguous.
