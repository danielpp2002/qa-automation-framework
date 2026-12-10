"""Validación de entradas al crear tickets: partición de equivalencia y valores límite."""
import pytest
from jsonschema import validate

from helpdesk_qa import schemas
from helpdesk_qa.api import ApiClient
from helpdesk_qa.data.factories import ticket_payload

pytestmark = [pytest.mark.api, pytest.mark.regression]


@pytest.mark.smoke
def test_crear_ticket_valido(user: ApiClient):
    payload = ticket_payload(priority="HIGH")
    body = user.expect(user.create_ticket(payload), 201)
    validate(body, schemas.TICKET)
    assert body["status"] == "OPEN"
    assert body["assignee"] is None
    assert body["reporter"]["id"] == user.user["id"]
    assert body["title"] == payload["title"]


@pytest.mark.parametrize("length", [5, 150], ids=["minimo-5", "maximo-150"])
def test_titulo_en_valores_limite_validos(user: ApiClient, length: int):
    user.expect(user.create_ticket(ticket_payload(title="T" * length)), 201)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "T" * 4),
        ("title", "T" * 151),
        ("title", ""),
        ("title", None),
        ("description", "corta"),
        ("description", "x" * 4001),
        ("priority", None),
        ("category", ""),
    ],
    ids=["titulo-4", "titulo-151", "titulo-vacio", "titulo-nulo", "descripcion-corta",
         "descripcion-4001", "prioridad-nula", "categoria-vacia"],
)
def test_campos_invalidos_devuelven_400_con_detalle(user: ApiClient, field: str, value):
    body = user.expect(user.create_ticket(ticket_payload(**{field: value})), 400)
    validate(body, schemas.ERROR)
    assert field in body["fieldErrors"]


@pytest.mark.parametrize("priority", ["URGENT", "low", "1"])
def test_prioridad_fuera_del_catalogo_devuelve_400(user: ApiClient, priority: str):
    user.expect(user.create_ticket(ticket_payload(priority=priority)), 400)


def test_json_mal_formado_devuelve_400(user: ApiClient):
    response = user.request("POST", "/api/tickets", data="{titulo: sin comillas",
                            headers={"Content-Type": "application/json"})
    user.expect(response, 400)


def test_campos_de_texto_se_guardan_sin_espacios_extremos(user: ApiClient):
    body = user.expect(user.create_ticket(ticket_payload(title="   Ticket con espacios   ")), 201)
    assert body["title"] == "Ticket con espacios"


def test_texto_con_html_se_almacena_literal(user: ApiClient):
    """El backend no ejecuta ni transforma HTML; la UI es responsable de escaparlo."""
    title = "<script>alert('xss')</script>"
    body = user.expect(user.create_ticket(ticket_payload(title=title)), 201)
    assert body["title"] == title
