"""New signal for Part 2: a device that was already used by another customer.

Idea from Part 1: device A8:20:66:58:8D:41 appears on Thao's account and later
on Lan's. A normal customer rarely pays from a device that another customer
used before. Neither Rule A nor Rule B looks at this.
"""


def shared_device_flags(rows):
    """Return {transaction_id: [other customers]} for flagged transactions.

    Works like a live check: a transaction is judged only with transactions
    that happened EARLIER (ties are broken by transaction id). So the first
    customer to use a device is never flagged, only the later ones.
    """
    seen = {}  # device -> set of customers who used it before
    flagged = {}
    for row in sorted(rows, key=lambda r: (r["time"], r["id"])):
        others = seen.get(row["device"], set()) - {row["customer"]}
        if others:
            flagged[row["id"]] = sorted(others)
        seen.setdefault(row["device"], set()).add(row["customer"])
    return flagged
