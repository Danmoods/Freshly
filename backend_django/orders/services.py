from .models import Order


ORDER_STATUS_TRANSITIONS = {

    Order.Status.PENDING: {
        Order.Status.CONFIRMED,
        Order.Status.REJECTED,
        Order.Status.CANCELLED
    },

    Order.Status.CONFIRMED: {
        Order.Status.PREPARING
    },

    Order.Status.PREPARING: {
        Order.Status.OUT_FOR_DELIVERY
    },

    Order.Status.OUT_FOR_DELIVERY: {
        Order.Status.DELIVERED
    },

    Order.Status.DELIVERED: set(),

    Order.Status.CANCELLED: set(),

    Order.Status.REJECTED: set()
}


def can_transition(current_status, new_status):

    allowed_statuses = ORDER_STATUS_TRANSITIONS.get(
        current_status, set()
    )

    return new_status in allowed_statuses