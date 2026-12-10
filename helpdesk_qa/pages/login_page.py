from playwright.sync_api import Locator

from .base_page import BasePage


class LoginPage(BasePage):
    path = "/login"

    @property
    def email(self) -> Locator:
        return self.page.get_by_label("Correo")

    @property
    def password(self) -> Locator:
        return self.page.get_by_label("Contraseña")

    @property
    def submit(self) -> Locator:
        return self.page.get_by_role("button", name="Ingresar")

    def login(self, email: str, password: str) -> None:
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()
