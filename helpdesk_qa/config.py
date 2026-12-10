"""Configuración centralizada, leída de variables de entorno o de un archivo .env."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_url: str = os.getenv("API_URL", "http://localhost:8080").rstrip("/")
    web_url: str = os.getenv("WEB_URL", "http://localhost:5173").rstrip("/")
    agent_email: str = os.getenv("AGENT_EMAIL", "agente@helpdesk.dev")
    admin_email: str = os.getenv("ADMIN_EMAIL", "admin@helpdesk.dev")
    demo_password: str = os.getenv("DEMO_PASSWORD", "Password123!")
    request_timeout: float = float(os.getenv("REQUEST_TIMEOUT", "10"))


settings = Settings()
