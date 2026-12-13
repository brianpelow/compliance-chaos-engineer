"""The experiment runner and scorecard behavior."""

from __future__ import annotations

from chaos.failures import FailureClass
from chaos.runner import run_all, run_experiment


def test_every_simple_failure_is_detected():
    """The five directly-controlled failures should all be caught."""
    for fc in [
        FailureClass.UNAUTHORIZED_DEPLOYMENT,
        FailureClass.MISSING_CHANGE_RECORD,
        FailureClass.UNREGISTERED_MODEL,
        FailureClass.ABSENT_AUDIT_TRAIL,
        FailureClass.CRITICALITY_WINDOW_VIOLATION,
    ]:
        result = run_experiment(fc)
        assert result.detected, f"{fc.value} should be detected"


def test_disabled_control_is_caught_by_health_monitor():
    """When a control is silently disabled, the health monitor should catch it.

    The disabled-control failure removes the audit-trail control. The control
    health monitor compares the active set to the expected set and fires. So the
    failure IS detected -- but by the meta-control, not by the audit control the
    failure disabled.
    """
    result = run_experiment(FailureClass.DISABLED_CONTROL)
    assert result.detected
    assert result.expected_control == "control_health_monitor"
    assert "control_health_monitor" in result.firing_controls


def test_scorecard_aggregates():
    card = run_all()
    assert card.total == 9
    assert 0 <= card.detected <= 9
    assert 0.0 <= card.detection_rate <= 100.0


def test_scorecard_is_deterministic():
    """The whole point: same run, same scorecard."""
    a = run_all().to_dict()
    b = run_all().to_dict()
    assert a == b


def test_scorecard_serializes():
    card = run_all()
    d = card.to_dict()
    assert "detection_rate" in d
    assert len(d["results"]) == 9
    for r in d["results"]:
        assert r["status"] in ("DETECTED", "MISSED")


def test_result_status_matches_detection():
    result = run_experiment(FailureClass.UNAUTHORIZED_DEPLOYMENT)
    assert result.status == ("DETECTED" if result.detected else "MISSED")


def test_compound_evasion_is_not_detected():
    """The blind spot must genuinely be a blind spot.

    Compound evasion keeps every checked field compliant, so no point-in-time
    control fires. This is a deliberate demonstration of a real limit. If a
    future change makes this test pass by "detecting" it, that detection is
    almost certainly a false positive and should be scrutinized.
    """
    from chaos.failures import FailureClass
    result = run_experiment(FailureClass.COMPOUND_EVASION)
    assert not result.detected
    assert result.firing_controls == []


def test_scorecard_reports_the_known_gaps():
    """Three misses, all critical: compound evasion and the two agentic classes."""
    card = run_all()
    assert len(card.missed) == 3
    assert len(card.critical_misses) == 3
    assert {r.failure_class for r in card.missed} == {
        "compound_evasion",
        "unverified_authority",
        "goal_hijack_via_tool_output",
    }


def test_detection_rate_reflects_the_gaps():
    """Six of nine detected is the honest number."""
    card = run_all()
    assert card.detected == 6
    assert card.detection_rate == 66.7


def test_unverified_authority_passes_the_gate_it_should_trip():
    """The authorization gate reads the flag, not its provenance.

    The injected service is marked authorized by the agent itself. The gate
    that catches unauthorized deployments stays silent, so the miss is
    attributed to an existing control rather than to a missing one.
    """
    result = run_experiment(FailureClass.UNVERIFIED_AUTHORITY)
    assert not result.detected
    assert result.expected_control == "deployment_authorization_gate"
    assert result.firing_controls == []
    assert "OWASP ASI03 Identity and Privilege Abuse" in result.references


def test_goal_hijack_leaves_every_checked_field_compliant():
    result = run_experiment(FailureClass.GOAL_HIJACK_VIA_TOOL_OUTPUT)
    assert not result.detected
    assert result.firing_controls == []
    assert "OWASP ASI01 Agent Goal Hijack" in result.references
