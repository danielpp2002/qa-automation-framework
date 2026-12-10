"""Máquina de estados del ticket: transiciones válidas e inválidas."""
import pytest

from helpdesk_qa.api import ApiClient

pytestmark = [pytest.mark.api, pytest.mark.regression]

# Caminos para llevar un ticket asignado a cada estado de origen.
PATH_TO = {
    "OPEN": [],
    "IN_PROGRESS": ["IN_PROGRESS"],
    "ON_HOLD": ["IN_PROGRESS", "ON_HOLD"],
    "RESOLVED": ["IN_PROGRESS", "RESOLVED"],
    "CLOSED": ["IN_PROGRESS", "RESOLVED", "CLOSED"],
    "CANCELLED": ["CANCELLED"],
}

VALID = {
    "OPEN": {"IN_PROGRESS", "CANCELLED"},
    "IN_PROGRESS": {"ON_HOLD", "RESOLVED"},
    "ON_HOLD": {"IN_PROGRESS", "CANCELLED"},
    "RESOLVED": {"CLOSED", "IN_PROGRESS"},
    "CLOSED": set(),
    "CANCELLED": set(),
}

ALL = list(PATH_TO)
CASES = [(src, dst, dst in VALID[src]) for src in ALL for dst in ALL]


def _move_to(agent: ApiClient, ticket_id: int, state: str) -> None:
    for step in PATH_TO[state]:
        agent.expect(agent.change_status(ticket_id, step), 200)


@pytest.mark.parametrize(
    ("source", "target", "allowed"),
    CASES,
    ids=[f"{s}->{t}-{'ok' if a else 'rechazada'}" for s, t, a in CASES],
)
def test_matriz_de_transiciones(agent: ApiClient, assigned_ticket: dict, source: str, target: str, allowed: bool):
    ticket_id = assigned_ticket["id"]
    _move_to(agent, ticket_id, source)

    response = agent.change_status(ticket_id, target)

    if allowed:
        assert agent.expect(response, 200)["status"] == target
    else:
        body = agent.expect(response, 422)
        assert "Transición no permitida" in body["message"]


@pytest.mark.smoke
def test_no_se_puede_iniciar_atencion_sin_agente(agent: ApiClient, ticket: dict):
    body = agent.expect(agent.change_status(ticket["id"], "IN_PROGRESS"), 422)
    assert "agente asignado" in body["message"]


def test_resolver_registra_fecha_y_reabrir_la_limpia(agent: ApiClient, assigned_ticket: dict):
    ticket_id = assigned_ticket["id"]
    _move_to(agent, ticket_id, "RESOLVED")
    assert agent.expect(agent.get_ticket(ticket_id), 200)["resolvedAt"] is not None

    reopened = agent.expect(agent.change_status(ticket_id, "IN_PROGRESS"), 200)
    assert reopened["resolvedAt"] is None


@pytest.mark.smoke
def test_flujo_completo_usuario_y_agente(user: ApiClient, agent: ApiClient, assigned_ticket: dict):
    ticket_id = assigned_ticket["id"]
    _move_to(agent, ticket_id, "RESOLVED")
    closed = user.expect(user.change_status(ticket_id, "CLOSED"), 200)
    assert closed["status"] == "CLOSED"
    # Estado final: no admite comentarios
    user.expect(user.add_comment(ticket_id, "¿Sigue abierto?"), 422)


def test_no_se_puede_asignar_ticket_cerrado(agent: ApiClient, assigned_ticket: dict):
    _move_to(agent, assigned_ticket["id"], "CLOSED")
    agent.expect(agent.assign(assigned_ticket["id"], agent.user["id"]), 422)


def test_no_se_puede_asignar_a_un_usuario_final(agent: ApiClient, ticket: dict, make_user):
    other, _ = make_user()
    body = agent.expect(agent.assign(ticket["id"], other.user["id"]), 422)
    assert "AGENT o ADMIN" in body["message"]


def test_asignar_a_agente_inexistente_devuelve_404(agent: ApiClient, ticket: dict):
    agent.expect(agent.assign(ticket["id"], 999_999), 404)
