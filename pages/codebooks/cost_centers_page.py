import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class CostCentersPage:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE MESTA TROŠKA
    # =====================================================

    def open(self):
        self.navigation.open_codebook("Mesto troška")

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True,
        )

        expect(create_button).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # KREIRANJE MESTA TROŠKA
    # =====================================================

    def create_cost_center(
        self,
        naziv: str,
        sifra: str,
    ):
        self.open()

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True,
        )

        expect(create_button).to_be_visible(timeout=10000)

        create_button.click()

        inputs = self.page.get_by_test_id("iui-text-input")

        # =================================================
        # NAZIV
        # =================================================

        naziv_input = inputs.first

        expect(naziv_input).to_be_visible(timeout=10000)

        naziv_input.click()
        naziv_input.fill(naziv)

        expect(naziv_input).to_have_value(naziv)

        # =================================================
        # ŠIFRA
        # =================================================

        sifra_input = inputs.nth(1)

        expect(sifra_input).to_be_visible(timeout=10000)

        sifra_input.click()
        sifra_input.fill(sifra)

        expect(sifra_input).to_have_value(sifra)

        # =================================================
        # POTVRDI
        # =================================================

        confirm_button = self.page.get_by_role(
            "button",
            name="Potvrdi",
            exact=True,
        )

        expect(confirm_button).to_be_visible(timeout=10000)

        confirm_button.click()

        # =================================================
        # PROVERA KREIRANOG MESTA TROŠKA
        # =================================================

        cost_center = self.page.get_by_text(
            naziv,
            exact=True,
        )

        expect(cost_center).to_be_visible(timeout=10000)

        print(f"\nKreirano mesto troška:" f"\nNaziv: {naziv}" f"\nŠifra: {sifra}")

        print(f"\nASSERT OK - mesto troška postoji: " f"{naziv}")

        return naziv
