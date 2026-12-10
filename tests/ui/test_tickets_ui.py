"""Pruebas de interfaz de extremo a extremo contra la API real."""
import re
import uuid

import pytest
from playwright.sync_api import Page, expect

from helpdesk_qa.config import settings
from helpdesk_qa.data.factories import ticket_payload
from helpdesk_qa.pages import DashboardPage, NewTicketPage, TicketDetailPage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


@pytest.mark.smoke
def test_usuario_crea_ticket_desde_la_ui(page: Page, login_as, make_user):
    _, data = make_user()
    tickets = login_as(data.email, data.password)
    title = f"Pantalla azul {uuid.uuid4().hex[:6]}"

    tickets.go_to_new_ticket()
    NewTicketPage(page).create(title, "El equipo se reinicia con pantalla azul al abrir Excel", "HIGH", "Hardware")

    detail = TicketDetailPage(page)
    expect(detail.title).to_contain_text(title)
    expect(detail.status).to_have_text("Abierto")
    expect(detail.priority).to_have_text("Alta")
    expect(detail.assignee).to_have_text("Sin asignar")


def test_validaciones_del_formulario_de_ticket(page: Page, login_as, make_user):
    _, data = make_user()
    tickets = login_as(data.email, data.password)
    tickets.go_to_new_ticket()
    form = NewTicketPage(page)
    form.fill("abc", "corta")
    form.submit()
    expect(form.field_error("al menos 5")).to_be_visible()
    expect(form.field_error("al menos 10")).to_be_visible()
    expect(page).to_have_url(re.compile(r"/tickets/new$"))


@pytest.mark.smoke
def test_agente_atiende_y_resuelve_ticket(page: Page, login_as, user, agent):
    ticket = user.expect(user.create_ticket(ticket_payload(priority="CRITICAL")), 201)
    login_as(settings.agent_email, settings.demo_password)
    detail = TicketDetailPage(page).open_ticket(ticket["id"])

    # Regla de negocio visible en la UI
    detail.do("Iniciar atención")
    expect(detail.alert).to_contain_text("agente asignado")

    detail.assign_to(agent.user["fullName"])
    expect(detail.assignee).to_have_text(agent.user["fullName"])
    detail.do("Iniciar atención")
    expect(detail.status).to_have_text("En progreso")
    detail.add_comment("Se reemplazó el cable de red")
    expect(detail.comments).to_have_count(1)
    detail.do("Marcar resuelto")
    expect(detail.status).to_have_text("Resuelto")

    # La UI y la API coinciden
    assert agent.expect(agent.get_ticket(ticket["id"]), 200)["status"] == "RESOLVED"


def test_comentario_interno_oculto_para_el_usuario_en_la_ui(page: Page, login_as, make_user, agent):
    client, data = make_user()
    ticket = client.expect(client.create_ticket(ticket_payload()), 201)
    agent.expect(agent.add_comment(ticket["id"], "Nota interna: proveedor sin stock", internal=True), 201)
    agent.expect(agent.add_comment(ticket["id"], "Estamos gestionando tu solicitud"), 201)

    login_as(data.email, data.password)
    detail = TicketDetailPage(page).open_ticket(ticket["id"])
    expect(detail.comments).to_have_count(1)
    expect(detail.comments.first).not_to_contain_text("proveedor")


def test_usuario_solo_puede_cancelar_su_ticket(page: Page, login_as, make_user):
    client, data = make_user()
    ticket = client.expect(client.create_ticket(ticket_payload()), 201)
    login_as(data.email, data.password)
    detail = TicketDetailPage(page).open_ticket(ticket["id"])
    expect(detail.action("Iniciar atención")).to_have_count(0)
    detail.do("Cancelar ticket")
    expect(detail.status).to_have_text("Cancelado")


def test_busqueda_y_filtros_en_el_listado(page: Page, login_as, make_user):
    client, data = make_user()
    tag = uuid.uuid4().hex[:6]
    client.expect(client.create_ticket(ticket_payload(title=f"VPN {tag} caída", priority="HIGH")), 201)
    client.expect(client.create_ticket(ticket_payload(title=f"Correo {tag} lento", priority="LOW")), 201)

    tickets = login_as(data.email, data.password)
    expect(tickets.rows).to_have_count(2)
    tickets.search("vpn")
    expect(tickets.rows).to_have_count(1)
    expect(page).to_have_url(re.compile(r"q=vpn"))
    tickets.search("")
    tickets.filter_priority("LOW")
    expect(tickets.rows).to_have_count(1)
    expect(tickets.rows.first).to_contain_text("Correo")
    tickets.filter_status("CLOSED")
    expect(tickets.empty_state).to_be_visible()


def test_dashboard_coincide_con_la_api(page: Page, login_as, agent):
    expected = agent.expect(agent.dashboard(), 200)
    login_as(settings.agent_email, settings.demo_password)
    dashboard = DashboardPage(page)
    dashboard.open()
    expect(dashboard.total).to_have_text(str(expected["total"]))
    expect(dashboard.sla_breached).to_have_text(str(expected["activeSlaBreached"]))
