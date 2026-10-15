"""Educational receipt review using fictional customer verification states."""

PENDING = "Pending Review"
DECISIONS = ("Cleared", "Escalated")
KYC = {"Synthetic Customer A": "Verified in demo", "Synthetic Customer B": "Verification pending",
       "Synthetic Customer C": "Verified in demo"}


def control_cases(receipts):
    cases = []
    for index, row in enumerate(receipts, start=1):
        kyc = KYC.get(row["customer"], "Identity unavailable")
        if row["status"] != "Matched":
            trigger = row["status"]
        elif kyc != "Verified in demo":
            trigger = "Synthetic customer verification incomplete"
        else:
            continue
        cases.append(dict(case_id=f"CASE-{index:02}", bank_reference=row["bank_reference"],
                          trigger=trigger, synthetic_kyc=kyc))
    return cases


