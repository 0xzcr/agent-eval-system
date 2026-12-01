from datetime import date, timedelta

# Purchase dates are relative to today so the 30-day refund rule gives the same answer on every run:
# user123's items are recent (refundable); user126's water bottle is 45 days old (not refundable).
TODAY = date.today()


def days_ago(days):
    """ISO date `days` days before today."""
    return (TODAY - timedelta(days=days)).isoformat()


users_data = {
    "user123": {
        "book": {"price": 23, "purchased_on": days_ago(5)},
        "pen": {"price": 7, "purchased_on": days_ago(12)},
    },
    "user126": {
        "backpack": {"price": 45, "purchased_on": days_ago(10)},
        "water_bottle": {"price": 12, "purchased_on": days_ago(45)},
    },
}
