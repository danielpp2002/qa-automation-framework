"""Pruebas de interfaz: autenticación y navegación por rol."""
import re

import pytest
from playwright.sync_api import Page, expect

from helpdesk_qa.config import settings
from helpdesk_qa.pages import LoginPage, TicketsPage

pytestmark = [pytest.mark.ui]


@pytest.mark.smoke
def test_login_exitoso_muestra_el_listado(page: Page, login_as):
    tickets = login_as(settings.agent_email, settings.demo_password)
    expect(tickets.current_user).to_contain_text("AGENT")
    expect(page).to_have_url(re.compile(r"/tickets$"))


def test_login_con_clave_incorrecta_muestra_error(page: Page):
    login = LoginPage(page)
    login.open()
    login.login(settings.agent_email, "ClaveIncorrecta1")
    expect(login.alert).to_have_text("Credenciales inválidas")
    expect(page).to_have_url(re.compile(r"/login$"))


def test_boton_ingresar_deshabilitado_con_campos_vacios(page: Page):
    login = LoginPage(page)
    login.open()
    expect(login.submit).to_be_disabled()
    login.email.fill(settings.agent_email)
    expect(login.submit).to_be_disabled()
    login.password.fill("x")
    expect(login.submit).to_be_enabled()


def test_ruta_protegida_redirige_a_login(page: Page):
    TicketsPage(page).open()
    expect(page).to_have_url(re.compile(r"/login$"))


def test_cerrar_sesion(page: Page, login_as):
    tickets = login_as(settings.agent_email, settings.demo_password)
    tickets.logout()
    expect(page).to_have_url(re.compile(r"/login$"))
    TicketsPage(page).open()
    expect(page).to_have_url(re.compile(r"/login$"))


def test_usuario_final_no_ve_el_dashboard(page: Page, login_as, make_user):
    _, data = make_user()
    tickets = login_as(data.email, data.password)
    expect(tickets.nav.get_by_role("link", name="Dashboard")).to_have_count(0)
