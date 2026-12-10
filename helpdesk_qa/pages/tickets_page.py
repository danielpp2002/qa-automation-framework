from playwright.sync_api import Locator

from .base_page import BasePage


class TicketsPage(BasePage):
    path = "/tickets"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Tickets", exact=True)

    @property
    def rows(self) -> Locator:
        return self.page.get_by_test_id("ticket-row")

    @property
    def empty_state(self) -> Locator:
        return self.page.get_by_test_id("empty-state")

    def search(self, text: str) -> None:
        self.page.get_by_label("Buscar por título").fill(text)
        self.page.get_by_role("button", name="Buscar").click()

    def filter_status(self, status: str) -> None:
        self.page.get_by_label("Filtrar por estado").select_option(status)

    def filter_priority(self, priority: str) -> None:
        self.page.get_by_label("Filtrar por prioridad").select_option(priority)

    def open_ticket(self, title: str) -> None:
        self.page.get_by_role("link", name=title).click()

    def go_to_new_ticket(self) -> None:
        self.page.get_by_role("link", name="+ Nuevo ticket").click()
