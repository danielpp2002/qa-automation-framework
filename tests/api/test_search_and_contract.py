"""Búsqueda, filtros, paginación y contratos de respuesta."""
import uuid

import pytest
from jsonschema import validate

from helpdesk_qa import schemas
from helpdesk_qa.api import ApiClient
from helpdesk_qa.data.factories import ticket_payload

pytestmark = [pytest.mark.api]


@pytest.fixture
def tagged_tickets(user: ApiClient) -> str:
    tag = uuid.uuid4().hex[:6]
    for priority in ["LOW", "HIGH", "HIGH"]:
        user.expect(user.create_ticket(ticket_payload(title=f"Equipo {tag} {priority}", priority=priority)), 201)
    return tag


@pytest.mark.regression
def test_busqueda_por_texto_no_distingue_mayusculas(user: ApiClient, tagged_tickets: str):
    listing = user.expect(user.list_tickets(q=f"EQUIPO {tagged_tickets.upper()}"), 200)
    assert listing["totalElements"] == 3


@pytest.mark.regression
def test_filtro_combinado_texto_y_prioridad(user: ApiClient, tagged_tickets: str):
    listing = user.expect(user.list_tickets(q=tagged_tickets, priority="HIGH"), 200)
    assert listing["totalElements"] == 2
    assert all(t["priority"] == "HIGH" for t in listing["content"])


@pytest.mark.regression
def test_paginacion(user: ApiClient, tagged_tickets: str):
    first = user.expect(user.list_tickets(q=tagged_tickets, size=2, page=0), 200)
    second = user.expect(user.list_tickets(q=tagged_tickets, size=2, page=1), 200)
    assert first["totalPages"] == 2
    assert len(first["content"]) == 2 and len(second["content"]) == 1
    ids = [t["id"] for t in first["content"] + second["content"]]
    assert len(set(ids)) == 3, "Las páginas no deben repetir registros"


@pytest.mark.regression
def test_orden_por_fecha_de_creacion_descendente(user: ApiClient, tagged_tickets: str):
    content = user.expect(user.list_tickets(q=tagged_tickets), 200)["content"]
    created = [t["createdAt"] for t in content]
    assert created == sorted(created, reverse=True)


@pytest.mark.regression
def test_filtro_con_valor_invalido_devuelve_400(user: ApiClient):
    user.expect(user.list_tickets(status="INEXISTENTE"), 400)


@pytest.mark.regression
@pytest.mark.parametrize("size", [0, -5, 10_000])
def test_tamano_de_pagina_fuera_de_rango_se_ajusta(user: ApiClient, size: int):
    body = user.expect(user.list_tickets(size=size), 200)
    assert 1 <= body["size"] <= 100


@pytest.mark.contract
@pytest.mark.smoke
def test_contrato_listado_de_tickets(user: ApiClient, ticket: dict):
    validate(user.expect(user.list_tickets(), 200), schemas.PAGE_OF_TICKETS)


@pytest.mark.contract
def test_contrato_detalle_de_ticket(agent: ApiClient, assigned_ticket: dict):
    body = agent.expect(agent.get_ticket(assigned_ticket["id"]), 200)
    validate(body, schemas.TICKET)
    validate(body["assignee"], schemas.USER)


@pytest.mark.contract
def test_contrato_dashboard(agent: ApiClient):
    validate(agent.expect(agent.dashboard(), 200), schemas.DASHBOARD)


@pytest.mark.contract
def test_contrato_de_errores(user: ApiClient):
    validate(user.expect(user.get_ticket(999_999), 404), schemas.ERROR)


@pytest.mark.smoke
def test_health_check(anonymous: ApiClient):
    assert anonymous.expect(anonymous.health(), 200)["status"] == "UP"
