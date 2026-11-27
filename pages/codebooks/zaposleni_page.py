import re

from playwright.sync_api import Page

from pages.navigation import Navigation


class ZaposleniPage:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    def open(self):
        self.navigation.open_codebook("Zaposleni")

    def create_employee(
        self,
        ime: str,
        prezime: str,
        evidencioni_broj: str
    ):
        self.open()

        self.page.locator("div").filter(
            has_text=re.compile(r"^Dodaj stavku$")
        ).click()

        self.page.get_by_role(
            "textbox",
            name="Ime",
            exact=True
        ).fill(ime)

        self.page.get_by_role(
            "textbox",
            name="Prezime"
        ).fill(prezime)

        self.page.get_by_role(
            "textbox",
            name="Evidencioni broj"
        ).fill(evidencioni_broj)

        # Za sada ostavljamo Codegen selektor
        # dok ne pronađemo stabilniji selektor za potvrdu.
        self.page.locator(
            ".flex.center > button"
        ).first.click()

        return f"{ime} {prezime}"