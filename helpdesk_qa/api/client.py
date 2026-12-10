"""Cliente HTTP de la API Helpdesk.

Encapsula `requests` para que las pruebas se lean como lenguaje de negocio
(`client.create_ticket(...)`) en lugar de detalles HTTP, y registra cada
petición para facilitar el diagnóstico de fallos.
"""
from __future__ import annotations

import logging
from typing import Any

import requests

from helpdesk_qa.config import settings

log = logging.getLogger("helpdesk_qa.api")


class ApiResponseError(AssertionError):
    """Respuesta con un código distinto al esperado."""


class ApiClient:
    def __init__(self, base_url: str = settings.api_url, token: str | None = None) -> None:
        self.base_url = base_url
        self.session = requests.Session()
        self.user: dict[str, Any] | None = None
        if token:
            self.set_token(token)

    # ------------------------------------------------------------------ core
    def set_token(self, token: str) -> None:
        self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", settings.request_timeout)
        response = self.session.request(method, f"{self.base_url}{path}", **kwargs)
        log.info("%s %s -> %s", method, path, response.status_code)
        return response

    @staticmethod
    def expect(response: requests.Response, status: int) -> Any:
        """Verifica el código HTTP y devuelve el JSON (o None si no hay cuerpo)."""
        if response.status_code != status:
            raise ApiResponseError(
                f"{response.request.method} {response.url}: se esperaba {status} "
                f"y se obtuvo {response.status_code}. Cuerpo: {response.text[:500]}"
            )
        return response.json() if response.content else None

    # ------------------------------------------------------------------ auth
    def register(self, full_name: str, email: str, password: str) -> requests.Response:
        return self.request("POST", "/api/auth/register",
                            json={"fullName": full_name, "email": email, "password": password})

    def login(self, email: str, password: str) -> requests.Response:
        return self.request("POST", "/api/auth/login", json={"email": email, "password": password})

    def authenticate(self, email: str, password: str) -> "ApiClient":
        body = self.expect(self.login(email, password), 200)
        self.set_token(body["token"])
        self.user = body["user"]
        return self

    def me(self) -> requests.Response:
        return self.request("GET", "/api/auth/me")

    # --------------------------------------------------------------- tickets
    def create_ticket(self, payload: dict[str, Any]) -> requests.Response:
        return self.request("POST", "/api/tickets", json=payload)

    def list_tickets(self, **params: Any) -> requests.Response:
        return self.request("GET", "/api/tickets", params={k: v for k, v in params.items() if v is not None})

    def get_ticket(self, ticket_id: int) -> requests.Response:
        return self.request("GET", f"/api/tickets/{ticket_id}")

    def change_status(self, ticket_id: int, status: str) -> requests.Response:
        return self.request("PATCH", f"/api/tickets/{ticket_id}/status", json={"status": status})

    def change_priority(self, ticket_id: int, priority: str) -> requests.Response:
        return self.request("PATCH", f"/api/tickets/{ticket_id}/priority", json={"priority": priority})

    def assign(self, ticket_id: int, agent_id: int) -> requests.Response:
        return self.request("PATCH", f"/api/tickets/{ticket_id}/assignee", json={"agentId": agent_id})

    def add_comment(self, ticket_id: int, body: str, internal: bool = False) -> requests.Response:
        return self.request("POST", f"/api/tickets/{ticket_id}/comments", json={"body": body, "internal": internal})

    def comments(self, ticket_id: int) -> requests.Response:
        return self.request("GET", f"/api/tickets/{ticket_id}/comments")

    # ----------------------------------------------------------------- otros
    def agents(self) -> requests.Response:
        return self.request("GET", "/api/users/agents")

    def dashboard(self) -> requests.Response:
        return self.request("GET", "/api/dashboard")

    def health(self) -> requests.Response:
        return self.request("GET", "/actuator/health")
