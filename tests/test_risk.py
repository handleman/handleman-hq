"""075 AC-3: class 3/protected work requires approval."""

from __future__ import annotations

from swarm import risk


def test_class_three_requires_approval_by_default() -> None:
    assert risk.requires_approval(["swarm/crew.py"], env={}) is True
    assert risk.requires_approval(["tests/test_x.py"], env={}) is False


def test_risk_approval_can_be_disabled() -> None:
    assert (
        risk.requires_approval(["swarm/crew.py"], env={"SWARM_RISK_APPROVAL": "0"})
        is False
    )
