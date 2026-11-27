import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class CostHoldersPage:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE NOSILACA TROŠKOVA
    # =====================================================

    def open(self):
        self.navigation.open_codebook("Nosioci troškova")

        heading = self.page.get_by_role(
            "heading",
            name="Nosioci troškova",
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # KREIRANJE NOSIOCA TROŠKOVA
    # =====================================================

    def create_cost_holder(
        self,
        naziv: str,
        sifra: str,
    ):
        self.open()

        add_button = self.page.locator("div").filter(
            has_text=re.compile(r"^Dodaj stavku$")
        )

        expect(add_button).to_be_visible(timeout=10000)

        add_button.click()

        # =================================================
        # NAZIV
        # =================================================

        naziv_input = self.page.get_by_role(
            "textbox",
            name="Naziv",
            exact=True,
        )

        expect(naziv_input).to_be_visible(timeout=10000)

        naziv_input.fill(naziv)

        expect(naziv_input).to_have_value(naziv)

        # =================================================
        # ŠIFRA
        # =================================================

        sifra_input = self.page.get_by_role(
            "textbox",
            name="Šifra",
            exact=True,
        )

        expect(sifra_input).to_be_visible(timeout=10000)

        sifra_input.fill(sifra)

        expect(sifra_input).to_have_value(sifra)

        # =================================================
        # SAČUVAJ
        # =================================================

        save_button = self.page.locator(".flex.center > button").first

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        self.page.wait_for_timeout(500)

        print(f"\nKreiran nosilac troškova:" f"\nNaziv: {naziv}" f"\nŠifra: {sifra}")

        return {
            "naziv": naziv,
            "sifra": sifra,
        }
