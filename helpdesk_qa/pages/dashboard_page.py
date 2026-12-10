from playwright.sync_api import Locator

from .base_page import BasePage


class DashboardPage(BasePage):
    path = "/dashboard"

    @property
    def total(self) -> Locator:
        return self.page.get_by_test_id("kpi-total").locator("strong")

    @property
    def sla_breached(self) -> Locator:
        return self.page.get_by_test_id("kpi-sla").locator("strong")
