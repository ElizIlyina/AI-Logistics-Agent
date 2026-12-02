
import pytest

from backend.app.services.order_lifecycle_service import OrderLifecycleService
from backend.app.services.order_state_repository import OrderStateRepository
from backend.app.services.order_service import OrderService


@pytest.fixture
def lifecycle(tmp_path):
    repository = OrderStateRepository(
        file_path=tmp_path / "order_state.json"
    )
    return OrderLifecycleService(repository=repository)


def test_get_existing_order(lifecycle):
    order = lifecycle.get_order("OZ-1001", "OZON")

    assert order.order_id == "OZ-1001"
    assert order.marketplace == "OZON"
    assert order.status == "NEW"


def test_get_unknown_order(lifecycle):
    with pytest.raises(ValueError, match="Order not found"):
        lifecycle.get_order("UNKNOWN-999", "OZON")


def test_valid_status_transition(lifecycle):
    updated_order = lifecycle.update_status(
        order_id="OZ-1001",
        new_status="AWAITING_PACKAGING",
        marketplace="OZON",
    )

    assert updated_order.status == "AWAITING_PACKAGING"


def test_reject_skipped_status_transition(lifecycle):
    with pytest.raises(ValueError, match="Transition"):
        lifecycle.update_status(
            order_id="OZ-1001",
            new_status="IN_DELIVERY",
            marketplace="OZON",
        )


def test_delivered_order_is_terminal(lifecycle):
    with pytest.raises(ValueError, match="Transition"):
        lifecycle.update_status(
            order_id="OZ-1003",
            new_status="CANCELLED",
            reason="Customer changed mind",
            marketplace="OZON",
        )


def test_cancelled_order_is_terminal(lifecycle):
    with pytest.raises(ValueError):
        lifecycle.update_status(
            order_id="OZ-1005",
            new_status="NEW",
            marketplace="OZON",
        )


@pytest.mark.parametrize("reason", [None, "", "  ", "ab"])
def test_cancellation_requires_valid_reason(lifecycle, reason):
    with pytest.raises(ValueError, match="Cancellation reason"):
        lifecycle.cancel_order(
            order_id="OZ-1001",
            reason=reason,
            marketplace="OZON",
        )


def test_cancel_order_saves_reason(lifecycle):
    order = lifecycle.cancel_order(
        order_id="OZ-1001",
        reason="Customer requested cancellation",
        marketplace="OZON",
    )

    assert order.status == "CANCELLED"
    assert order.incident == "Customer requested cancellation"


def test_repeated_cancellation_is_idempotent(lifecycle):
    first_result = lifecycle.cancel_order(
        order_id="OZ-1001",
        reason="Customer requested cancellation",
        marketplace="OZON",
    )

    second_result = lifecycle.cancel_order(
        order_id="OZ-1001",
        reason="Customer requested cancellation",
        marketplace="OZON",
    )

    history = lifecycle.get_order_history("OZ-1001", "OZON")

    assert first_result.status == "CANCELLED"
    assert second_result.status == "CANCELLED"
    assert len(history) == 1


def test_repeated_cancellation_with_different_reason_is_rejected(lifecycle):
    lifecycle.cancel_order(
        order_id="OZ-1001",
        reason="Customer requested cancellation",
        marketplace="OZON",
    )

    with pytest.raises(ValueError):
        lifecycle.cancel_order(
            order_id="OZ-1001",
            reason="Different cancellation reason",
            marketplace="OZON",
        )


def test_repeated_non_terminal_status_is_rejected(lifecycle):
    lifecycle.update_status(
        order_id="OZ-1001",
        new_status="AWAITING_PACKAGING",
        marketplace="OZON",
    )

    with pytest.raises(ValueError, match="already in status"):
        lifecycle.update_status(
            order_id="OZ-1001",
            new_status="AWAITING_PACKAGING",
            marketplace="OZON",
        )


def test_transition_history_contains_correct_data(lifecycle):
    lifecycle.update_status(
        order_id="OZ-1001",
        new_status="AWAITING_PACKAGING",
        marketplace="OZON",
    )

    history = lifecycle.get_order_history("OZ-1001", "OZON")

    assert len(history) == 1
    assert history[0].previous_status == "NEW"
    assert history[0].new_status == "AWAITING_PACKAGING"
    assert history[0].marketplace == "OZON"
    assert history[0].changed_at is not None


def test_state_persists_between_service_instances(tmp_path):
    repository = OrderStateRepository(
        file_path=tmp_path / "order_state.json"
    )

    first_service = OrderLifecycleService(repository=repository)

    first_service.update_status(
        order_id="OZ-1001",
        new_status="AWAITING_PACKAGING",
        marketplace="OZON",
    )

    second_repository = OrderStateRepository(
        file_path=tmp_path / "order_state.json"
    )
    second_service = OrderLifecycleService(
        repository=second_repository
    )

    order = second_service.get_order("OZ-1001", "OZON")

    assert order.status == "AWAITING_PACKAGING"


def test_order_service_remains_backward_compatible(tmp_path):
    repository = OrderStateRepository(
        file_path=tmp_path / "order_state.json"
    )

    lifecycle_service = OrderLifecycleService(repository=repository)

    lifecycle_service.update_status(
        order_id="OZ-1001",
        new_status="AWAITING_PACKAGING",
        marketplace="OZON",
    )

    orders = OrderService(
        state_repository=repository
    ).get_all_orders()

    updated_order = next(
        order for order in orders
        if order.order_id == "OZ-1001"
        and order.marketplace == "OZON"
    )

    assert len(orders) == 10
    assert updated_order.status == "AWAITING_PACKAGING"
