from playwright.sync_api import Locator

from .base_page import BasePage


class NewTicketPage(BasePage):
    path = "/tickets/new"

    def field_error(self, text: str) -> Locator:
        return self.page.locator(".field-error", has_text=text)

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Nuevo ticket")

    def fill(self, title: str, description: str, priority: str = "MEDIUM", category: str = "General") -> None:
        self.heading.wait_for()
        self.page.get_by_label("Título", exact=True).fill(title)
        self.page.get_by_label("Descripción", exact=True).fill(description)
        self.page.get_by_label("Prioridad").select_option(priority)
        self.page.get_by_label("Categoría").select_option(category)

    def submit(self) -> None:
        self.page.get_by_role("button", name="Crear ticket").click()

    def create(self, title: str, description: str, priority: str = "MEDIUM", category: str = "General") -> None:
        self.fill(title, description, priority, category)
        self.submit()
