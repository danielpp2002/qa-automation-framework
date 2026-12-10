"""Autenticación: registro, login y manejo de tokens JWT."""
import pytest
from jsonschema import validate

from helpdesk_qa import schemas
from helpdesk_qa.api import ApiClient
from helpdesk_qa.config import settings

pytestmark = [pytest.mark.api, pytest.mark.security]


@pytest.mark.smoke
def test_registro_exitoso_devuelve_token_y_rol_user(anonymous: ApiClient, user_data):
    body = anonymous.expect(anonymous.register(user_data.full_name, user_data.email, user_data.password), 201)
    validate(body, schemas.AUTH)
    assert body["user"]["role"] == "USER"
    assert body["user"]["email"] == user_data.email


@pytest.mark.smoke
def test_login_con_usuario_semilla(anonymous: ApiClient):
    body = anonymous.expect(anonymous.login(settings.agent_email, settings.demo_password), 200)
    validate(body, schemas.AUTH)
    assert body["user"]["role"] == "AGENT"


def test_registro_con_correo_duplicado_sin_distinguir_mayusculas(anonymous: ApiClient, user_data):
    anonymous.expect(anonymous.register(user_data.full_name, user_data.email, user_data.password), 201)
    response = anonymous.register(user_data.full_name, user_data.email.upper(), user_data.password)
    body = anonymous.expect(response, 409)
    validate(body, schemas.ERROR)


@pytest.mark.parametrize(
    ("email", "password"),
    [
        (settings.agent_email, "ClaveIncorrecta1"),
        ("no.existe@example.com", settings.demo_password),
    ],
    ids=["clave-incorrecta", "usuario-inexistente"],
)
def test_login_invalido_devuelve_401_con_mensaje_generico(anonymous: ApiClient, email, password):
    body = anonymous.expect(anonymous.login(email, password), 401)
    # El mensaje no debe revelar si el usuario existe (enumeración de usuarios).
    assert body["message"] == "Credenciales inválidas"


def test_me_devuelve_el_usuario_del_token(user: ApiClient):
    body = user.expect(user.me(), 200)
    validate(body, schemas.USER)
    assert body["id"] == user.user["id"]


@pytest.mark.smoke
def test_endpoint_protegido_sin_token_devuelve_401(anonymous: ApiClient):
    anonymous.expect(anonymous.list_tickets(), 401)


@pytest.mark.parametrize(
    "token",
    ["abc", "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ4In0.firma-falsa", ""],
    ids=["malformado", "firma-invalida", "vacio"],
)
def test_token_invalido_devuelve_401(token: str):
    client = ApiClient(token=token)
    client.expect(client.list_tickets(), 401)


def test_token_manipulado_devuelve_401(user: ApiClient):
    token = user.session.headers["Authorization"].removeprefix("Bearer ")
    header, payload, signature = token.split(".")
    tampered = ApiClient(token=f"{header}.{payload}.{signature[::-1]}")
    tampered.expect(tampered.me(), 401)


def test_la_respuesta_no_expone_el_hash_de_la_clave(user: ApiClient):
    body = user.expect(user.me(), 200)
    assert not {"password", "passwordHash"} & body.keys()
