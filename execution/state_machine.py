"""Alpha Trading 305 - Order Lifecycle State Machine.

Enforces strictly valid order transitions and prevents invalid state mutations.
"""

from enum import Enum
from typing import Dict, Set


class OrderState(str, Enum):
    """Formal lifecycle states for trading orders."""
    PENDING_RISK = "PENDING_RISK"
    RISK_APPROVED = "RISK_APPROVED"
    RISK_REJECTED = "RISK_REJECTED"
    SUBMITTED = "SUBMITTED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    REJECTED_BY_BROKER = "REJECTED_BY_BROKER"


class OrderStateMachine:
    """Deterministic state transition validator."""

    ALLOWED_TRANSITIONS: Dict[OrderState, Set[OrderState]] = {
        OrderState.PENDING_RISK: {OrderState.RISK_APPROVED, OrderState.RISK_REJECTED, OrderState.CANCELLED},
        OrderState.RISK_APPROVED: {OrderState.SUBMITTED, OrderState.CANCELLED},
        OrderState.RISK_REJECTED: set(),  # Terminal state
        OrderState.SUBMITTED: {
            OrderState.PARTIALLY_FILLED,
            OrderState.FILLED,
            OrderState.CANCELLED,
            OrderState.EXPIRED,
            OrderState.REJECTED_BY_BROKER,
        },
        OrderState.PARTIALLY_FILLED: {OrderState.FILLED, OrderState.CANCELLED, OrderState.EXPIRED},
        OrderState.FILLED: set(),  # Terminal state
        OrderState.CANCELLED: set(),  # Terminal state
        OrderState.EXPIRED: set(),  # Terminal state
        OrderState.REJECTED_BY_BROKER: set(),  # Terminal state
    }

    @classmethod
    def can_transition(cls, from_state: OrderState, to_state: OrderState) -> bool:
        """Check if transition from current state to target state is legally permitted."""
        return to_state in cls.ALLOWED_TRANSITIONS.get(from_state, set())

    @classmethod
    def validate_transition(cls, from_state: OrderState, to_state: OrderState) -> None:
        """Raise error if illegal state transition is attempted."""
        if not cls.can_transition(from_state, to_state):
            raise ValueError(f"Illegal order state transition from {from_state.value} to {to_state.value}")
