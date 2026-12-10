import re

from playwright.sync_api import Locator

from .base_page import BasePage


class TicketDetailPage(BasePage):

    def open_ticket(self, ticket_id: int) -> "TicketDetailPage":
        self.path = f"/tickets/{ticket_id}"
        self.open()
        return self

    @property
    def title(self) -> Locator:
        return self.page.get_by_test_id("ticket-title")

    @property
    def status(self) -> Locator:
        return self.page.get_by_test_id("status-badge")

    @property
    def priority(self) -> Locator:
        return self.page.get_by_test_id("priority-badge")

    @property
    def assignee(self) -> Locator:
        return self.page.get_by_test_id("assignee")

    @property
    def comments(self) -> Locator:
        return self.page.get_by_test_id("comments").locator("li")

    def action(self, name: str) -> Locator:
        return self.page.get_by_role("button", name=name)

    def do(self, name: str) -> None:
        self.action(name).click()

    def assign_to(self, agent_name: str) -> None:
        self.page.get_by_label("Asignar a").select_option(label=agent_name)

    def add_comment(self, text: str, internal: bool = False) -> None:
        self.page.get_by_label("Nuevo comentario").fill(text)
        if internal:
            self.page.get_by_label(re.compile("Comentario interno")).check()
        self.page.get_by_role("button", name="Comentar").click()
