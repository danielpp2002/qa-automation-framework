"""Generación de datos de prueba únicos y realistas con Faker (locale es_CO)."""
from __future__ import annotations

import uuid
from dataclasses import dataclass

from faker import Faker

fake = Faker("es_CO")

CATEGORIES = ["Accesos", "Hardware", "Software", "Redes", "Infraestructura", "General"]


@dataclass
class UserData:
    full_name: str
    email: str
    password: str


def new_user() -> UserData:
    """Usuario con correo único para que las pruebas sean independientes y repetibles."""
    suffix = uuid.uuid4().hex[:8]
    return UserData(full_name=fake.name(), email=f"qa.{suffix}@example.com", password="Qa-Pass-2026!")


def ticket_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "title": f"[QA] {fake.sentence(nb_words=5).rstrip('.')}"[:150],
        "description": fake.paragraph(nb_sentences=3),
        "priority": "MEDIUM",
        "category": fake.random_element(CATEGORIES),
    }
    payload.update(overrides)
    return payload
