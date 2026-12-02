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

        # =================================================
        # PROVERA DA LI JE FORMA VEĆ OTVORENA
        # =================================================

        table = self.page.get_by_role("table")

        naziv_input = table.get_by_role(
            "textbox",
            name="Naziv",
            exact=True,
        )

        sifra_input = table.get_by_role(
            "textbox",
            name="Šifra",
            exact=True,
        )

        add_button = table.get_by_text(
            "Dodaj stavku",
            exact=True,
        )

        expect(naziv_input.or_(add_button).first).to_be_visible(timeout=10000)

        if naziv_input.is_visible():

            print("\nINFO - Forma za kreiranje " "nosioca troškova već je otvorena.")

        else:

            expect(add_button).to_be_visible(timeout=10000)

            add_button.click()

            print("\nINFO - Forma za kreiranje " "nosioca troškova otvorena.")

        # =================================================
        # PROVERA PRAZNE FORME
        # =================================================

        expect(naziv_input).to_be_visible(timeout=10000)
        expect(sifra_input).to_be_visible(timeout=10000)

        expect(naziv_input).to_have_value("")
        expect(sifra_input).to_have_value("")

        # =================================================
        # NAZIV
        # =================================================

        naziv_input.fill(naziv)

        expect(naziv_input).to_have_value(naziv)

        # =================================================
        # ŠIFRA
        # =================================================

        sifra_input.fill(sifra)

        expect(sifra_input).to_have_value(sifra)

        # =================================================
        # SAČUVAJ
        # =================================================

        save_button = self.page.locator(".flex.center > button").first

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        # =================================================
        # PROVERA KREIRANOG NOSIOCA TROŠKOVA
        # =================================================

        created_row = table.get_by_role("row").filter(
            has=self.page.get_by_role(
                "cell",
                name=sifra,
                exact=True,
            )
        )

        expect(created_row).to_be_visible(timeout=10000)

        expect(
            created_row.get_by_role(
                "cell",
                name=naziv,
                exact=True,
            )
        ).to_be_visible(timeout=10000)

        print(f"\nKreiran nosilac troškova:" f"\nNaziv: {naziv}" f"\nŠifra: {sifra}")

        print(f"\nASSERT OK - nosilac troškova postoji: {sifra}")

        return {
            "naziv": naziv,
            "sifra": sifra,
        }
