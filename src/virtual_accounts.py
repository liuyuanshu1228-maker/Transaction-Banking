"""Attribute already-posted synthetic receipts to virtual account identifiers."""

MAPPINGS = (
    {"virtual_account": "SYN-VA-101", "master_account": "SG", "customer": "Synthetic Customer A"},
    {"virtual_account": "SYN-VA-102", "master_account": "SG", "customer": "Synthetic Customer B"},
    {"virtual_account": "SYN-VA-103", "master_account": "SG", "customer": "Synthetic Customer C"},
)


def reconcile(receipts, mappings):
    by_id = {row["virtual_account"]: row for row in mappings}
    if len(by_id) != len(mappings):
        raise ValueError("Virtual account identifiers must be unique.")
    seen = set()
    results = []
    for receipt in receipts:
        reference = receipt["bank_reference"]
        virtual = receipt["virtual_account"]
        match = by_id.get(virtual)
        if reference in seen:
            status = "Duplicate bank reference"
        elif not virtual:
            status = "Missing virtual reference"
        elif not match or match["master_account"] != receipt["posted_account"]:
            status = "Unmatched virtual reference"
        else:
            status = "Matched"
        seen.add(reference)
        customer = match["customer"] if status == "Matched" else None
        results.append(dict(receipt, status=status, customer=customer,
                            receipt_sgd=receipt["amount_minor"] / 100))
    return results


