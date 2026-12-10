"""Control de acceso por rol y aislamiento de datos entre usuarios."""
import pytest

from helpdesk_qa.api import ApiClient
from helpdesk_qa.data.factories import ticket_payload

pytestmark = [pytest.mark.api, pytest.mark.security]


@pytest.mark.smoke
def test_usuario_no_ve_tickets_de_otro_usuario(make_user):
    laura, _ = make_user()
    pedro, _ = make_user()
    ticket = laura.expect(laura.create_ticket(ticket_payload()), 201)

    # Responde 404 (no 403) para no revelar que el recurso existe
    pedro.expect(pedro.get_ticket(ticket["id"]), 404)
    pedro.expect(pedro.comments(ticket["id"]), 404)
    pedro.expect(pedro.add_comment(ticket["id"], "intento"), 404)
    listing = pedro.expect(pedro.list_tickets(size=100), 200)
    assert ticket["id"] not in [t["id"] for t in listing["content"]]


def test_listado_de_usuario_solo_contiene_sus_tickets(user: ApiClient, make_user):
    other, _ = make_user()
    other.expect(other.create_ticket(ticket_payload()), 201)
    for _ in range(2):
        user.expect(user.create_ticket(ticket_payload()), 201)

    listing = user.expect(user.list_tickets(size=100), 200)
    assert listing["totalElements"] == 2
    assert {t["reporter"]["id"] for t in listing["content"]} == {user.user["id"]}


def test_agente_ve_tickets_de_cualquier_usuario(agent: ApiClient, ticket: dict):
    agent.expect(agent.get_ticket(ticket["id"]), 200)


@pytest.mark.parametrize(
    ("action", "expected_for_user"),
    [
        (lambda c, t: c.assign(t, c.user["id"]), 403),
        (lambda c, t: c.change_priority(t, "LOW"), 403),
        (lambda c, t: c.change_status(t, "IN_PROGRESS"), 403),
        (lambda c, t: c.dashboard(), 403),
        (lambda c, t: c.agents(), 403),
        (lambda c, t: c.add_comment(t, "nota interna", internal=True), 403),
    ],
    ids=["asignar", "cambiar-prioridad", "iniciar-atencion", "dashboard", "listar-agentes", "comentario-interno"],
)
def test_operaciones_reservadas_al_soporte(user: ApiClient, ticket: dict, action, expected_for_user: int):
    user.expect(action(user, ticket["id"]), expected_for_user)


def test_autor_puede_cancelar_su_ticket(user: ApiClient, ticket: dict):
    assert user.expect(user.change_status(ticket["id"], "CANCELLED"), 200)["status"] == "CANCELLED"


def test_comentarios_internos_no_son_visibles_para_el_usuario(user: ApiClient, agent: ApiClient, ticket: dict):
    agent.expect(agent.add_comment(ticket["id"], "Escalar a proveedor", internal=True), 201)
    agent.expect(agent.add_comment(ticket["id"], "Estamos revisando tu caso"), 201)

    user_view = user.expect(user.comments(ticket["id"]), 200)
    agent_view = agent.expect(agent.comments(ticket["id"]), 200)

    assert [c["body"] for c in user_view] == ["Estamos revisando tu caso"]
    assert len(agent_view) == 2


@pytest.mark.parametrize("role_fixture", ["agent", "admin"])
def test_soporte_accede_al_dashboard(request, role_fixture: str):
    client: ApiClient = request.getfixturevalue(role_fixture)
    client.expect(client.dashboard(), 200)
