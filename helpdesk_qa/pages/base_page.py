"""Page Object base: navegación y elementos comunes a todas las pantallas."""
from playwright.sync_api import Locator, Page

from helpdesk_qa.config import settings


class BasePage:
    path = "/"

    def __init__(self, page: Page) -> None:
        self.page = page

    def open(self) -> "BasePage":
        self.page.goto(f"{settings.web_url}{self.path}")
        return self

    @property
    def nav(self) -> Locator:
        return self.page.get_by_role("navigation", name="Principal")

    @property
    def current_user(self) -> Locator:
        return self.page.get_by_test_id("current-user")

    @property
    def alert(self) -> Locator:
        return self.page.get_by_role("alert")

    @property
    def notice(self) -> Locator:
        return self.page.get_by_role("status")

    def logout(self) -> None:
        self.page.get_by_role("button", name="Salir").click()
