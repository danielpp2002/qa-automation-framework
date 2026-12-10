"""Fixtures compartidas: clientes de API autenticados por rol, datos únicos y sesiones de navegador."""
from __future__ import annotations

from collections.abc import Callable

import pytest
import requests

from helpdesk_qa.api import ApiClient
from helpdesk_qa.config import settings
from helpdesk_qa.data.factories import UserData, new_user, ticket_payload


def pytest_sessionstart(session: pytest.Session) -> None:
    """Falla rápido con un mensaje claro si el sistema bajo prueba no está disponible."""
    try:
        requests.get(f"{settings.api_url}/actuator/health", timeout=5).raise_for_status()
    except requests.RequestException as exc:
        pytest.exit(f"La API no está disponible en {settings.api_url}: {exc}", returncode=3)


@pytest.fixture
def anonymous() -> ApiClient:
    return ApiClient()


@pytest.fixture(scope="session")
def agent() -> ApiClient:
    return ApiClient().authenticate(settings.agent_email, settings.demo_password)


@pytest.fixture(scope="session")
def admin() -> ApiClient:
    return ApiClient().authenticate(settings.admin_email, settings.demo_password)


@pytest.fixture
def user_data() -> UserData:
    return new_user()


@pytest.fixture
def make_user() -> Callable[[], tuple[ApiClient, UserData]]:
    """Fábrica de usuarios finales recién registrados (aislamiento entre pruebas)."""

    def _make() -> tuple[ApiClient, UserData]:
        data = new_user()
        client = ApiClient()
        body = client.expect(client.register(data.full_name, data.email, data.password), 201)
        client.set_token(body["token"])
        client.user = body["user"]
        return client, data

    return _make


@pytest.fixture
def user(make_user) -> ApiClient:
    client, _ = make_user()
    return client


@pytest.fixture
def ticket(user: ApiClient) -> dict:
    """Ticket recién creado por `user`."""
    return user.expect(user.create_ticket(ticket_payload()), 201)


@pytest.fixture
def assigned_ticket(ticket: dict, agent: ApiClient) -> dict:
    return agent.expect(agent.assign(ticket["id"], agent.user["id"]), 200)


# ----------------------------------------------------------------- UI

@pytest.fixture
def browser_context_args(browser_context_args: dict) -> dict:
    return {**browser_context_args, "viewport": {"width": 1366, "height": 768}, "locale": "es-CO"}


@pytest.fixture
def login_as(page):
    """Inicia sesión en la UI con las credenciales dadas y espera el listado de tickets."""
    from helpdesk_qa.pages import LoginPage, TicketsPage

    def _login(email: str, password: str) -> TicketsPage:
        login_page = LoginPage(page)
        login_page.open()
        login_page.login(email, password)
        tickets = TicketsPage(page)
        tickets.heading.wait_for()
        return tickets

    return _login
