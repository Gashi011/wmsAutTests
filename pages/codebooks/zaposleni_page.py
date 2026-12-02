from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class ZaposleniPage:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE ŠIFARNIKA ZAPOSLENI
    # =====================================================

    def open(self):
        self.navigation.open_codebook("Zaposleni")

        heading = self.page.get_by_role(
            "heading",
            name="Zaposleni",
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

    # =====================================================
    # KREIRANJE ZAPOSLENOG
    # =====================================================

    def create_employee(
        self,
        ime: str,
        prezime: str,
        evidencioni_broj: str,
    ):
        self.open()

        # =================================================
        # DODAJ STAVKU
        # =================================================

        add_button = self.page.get_by_text(
            "Dodaj stavku",
            exact=True,
        )

        expect(add_button).to_be_visible(timeout=10000)

        add_button.scroll_into_view_if_needed()

        add_button.click()

        print("\nForma za kreiranje zaposlenog otvorena.")

        # =================================================
        # IME
        # =================================================

        ime_input = self.page.get_by_role(
            "textbox",
            name="Ime",
            exact=True,
        )

        expect(ime_input).to_be_visible(timeout=10000)

        ime_input.fill(ime)

        # =================================================
        # PREZIME
        # =================================================

        self.page.get_by_role(
            "textbox",
            name="Prezime",
        ).fill(prezime)

        # =================================================
        # EVIDENCIONI BROJ
        # =================================================

        self.page.get_by_role(
            "textbox",
            name="Evidencioni broj",
        ).fill(evidencioni_broj)

        # =================================================
        # SAČUVAJ ZAPOSLENOG
        # =================================================

        save_button = self.page.locator(".flex.center > button").first

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        print(
            f"\nKreiran zaposleni:"
            f"\nIme: {ime}"
            f"\nPrezime: {prezime}"
            f"\nEvidencioni broj: {evidencioni_broj}"
        )

        return f"{ime} {prezime}"
