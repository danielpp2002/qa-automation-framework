"""Cálculo de la fecha límite (SLA) según la prioridad."""
from datetime import datetime, timedelta

import pytest

from helpdesk_qa.api import ApiClient
from helpdesk_qa.data.factories import ticket_payload

pytestmark = [pytest.mark.api, pytest.mark.regression]

SLA_HOURS = {"LOW": 72, "MEDIUM": 24, "HIGH": 8, "CRITICAL": 2}


def _parse(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@pytest.mark.parametrize(("priority", "hours"), SLA_HOURS.items())
def test_fecha_limite_segun_prioridad(user: ApiClient, priority: str, hours: int):
    body = user.expect(user.create_ticket(ticket_payload(priority=priority)), 201)
    assert _parse(body["dueAt"]) - _parse(body["createdAt"]) == timedelta(hours=hours)
    assert body["slaBreached"] is False


def test_cambiar_prioridad_recalcula_sla_desde_la_creacion(agent: ApiClient, ticket: dict):
    body = agent.expect(agent.change_priority(ticket["id"], "CRITICAL"), 200)
    assert _parse(body["dueAt"]) - _parse(body["createdAt"]) == timedelta(hours=2)


def test_usuario_final_no_puede_cambiar_prioridad(user: ApiClient, ticket: dict):
    user.expect(user.change_priority(ticket["id"], "CRITICAL"), 403)
