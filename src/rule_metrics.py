"""Precision, recall and review-capacity numbers for the two rules in Part 2."""

DAILY_TRANSACTIONS = 50_000
DAILY_FRAUD = 200
DAILY_REVIEWS = 300


def precision(fraud_found, flagged):
    return fraud_found / flagged


def recall(fraud_found, total_fraud=DAILY_FRAUD):
    return fraud_found / total_fraud


def fraud_found_when_reviewing(flagged, fraud_among_flagged, reviews=DAILY_REVIEWS):
    """Expected fraud found if analysts review `reviews` flagged transactions
    picked in no particular order (so each has the rule's precision)."""
    reviewed = min(flagged, reviews)
    return reviewed * precision(fraud_among_flagged, flagged)
