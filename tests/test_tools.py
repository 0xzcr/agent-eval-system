"""Deterministic checks of the tools and the golden data. No model or server needed."""

from datetime import date

from agent.data import users_data
from agent.objects import PurchaseItem
from agent.tools import calculate_right_refund, get_today_date, get_user_purchase_history, issue_refund_ticket
from evaluation.dataset import dataset


def test_purchase_history_for_a_known_and_an_unknown_user():
    assert set(get_user_purchase_history.invoke({"user": "user123"})) == {"book", "pen"}
    assert get_user_purchase_history.invoke({"user": "user999"}) == {"status": "there was no username found"}


def test_refund_adds_up_only_the_requested_items():
    items = [PurchaseItem(name="book"), PurchaseItem(name="pen")]
    assert calculate_right_refund.invoke({"user": "user123", "items": items}) == "the value of the refund is: 30"
    only_book = [PurchaseItem(name="book")]
    assert calculate_right_refund.invoke({"user": "user123", "items": only_book}) == "the value of the refund is: 23"


def test_ticket_and_date_tools():
    assert "30" in issue_refund_ticket.invoke({"user": "user123", "refund_amount": 30})
    assert get_today_date.invoke({}) == date.today().isoformat()


def test_data_makes_the_30_day_rule_decidable():
    def age_in_days(user, item):
        return (date.today() - date.fromisoformat(users_data[user][item]["purchased_on"])).days

    assert age_in_days("user123", "book") <= 30
    assert age_in_days("user126", "backpack") <= 30
    assert age_in_days("user126", "water_bottle") > 30     # the golden expects this refusal


def test_every_golden_uses_only_real_tools():
    real_tools = {"get_user_purchase_history", "calculate_right_refund", "issue_refund_ticket", "get_today_date"}
    for golden in dataset.goldens:
        assert {call.name for call in golden.expected_tools} <= real_tools
