import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class MagaciniPage:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    def open(self):
        self.navigation.open_codebook("Magacini")

    def _select_dropdown(
        self,
        index: int,
        option_name: str
    ):
        # Svi React Select inputi na formi,
        # tačno redom kako ih Codegen vidi.
        dropdowns = self.page.locator(
            "input[id^='react-select-'][id$='-input']"
        )

        dropdown = dropdowns.nth(index)

        expect(
            dropdown
        ).to_be_visible(timeout=10000)

        # Zatvori nešto što je eventualno ostalo otvoreno
        self.page.keyboard.press("Escape")

        dropdown.click()

        # Sačekaj da se lista stvarno pojavi
        listbox = self.page.get_by_role("listbox")

        expect(
            listbox
        ).to_be_visible(timeout=10000)

        # Opcije u ERP-u nekad imaju "-" ili šifru ispred naziva,
        # zato tražimo sadržaj, a ne exact string.
        option = self.page.get_by_role(
            "option",
            name=re.compile(
                re.escape(option_name),
                re.IGNORECASE
            )
        )

        expect(
            option
        ).to_be_visible(timeout=10000)

        option.click()

        # Sačekaj da React završi izbor.
        try:
            expect(
                listbox
            ).to_be_hidden(timeout=3000)
        except AssertionError:
            self.page.keyboard.press("Escape")

        # Daj komponenti kratko vreme da završi update.
        self.page.wait_for_timeout(400)

    def create_warehouse(
        self,
        sifra: str,
        naziv: str,
        magacioner_option: str,
        ulica: str,
        grad: str
    ):
        self.open()

        self.page.get_by_role(
            "button",
            name="Kreiraj"
        ).click()

        heading = self.page.get_by_role(
            "heading",
            name="Magacin / Dodaj magacin"
        )

        expect(
            heading
        ).to_be_visible(timeout=10000)

        inputs = self.page.get_by_test_id(
            "iui-text-input"
        )

        # -------------------------------------------------
        # ŠIFRA
        # -------------------------------------------------

        sifra_input = inputs.first

        sifra_input.click()
        sifra_input.fill(sifra)

        expect(
            sifra_input
        ).to_have_value(sifra)

        # -------------------------------------------------
        # NAZIV
        # -------------------------------------------------

        naziv_input = inputs.nth(1)

        naziv_input.click()
        naziv_input.fill(naziv)

        expect(
            naziv_input
        ).to_have_value(naziv)

        # -------------------------------------------------
        # SVRHA
        # React Select 0
        # -------------------------------------------------

        self._select_dropdown(
            0,
            "Skladište – zaliha"
        )

        # -------------------------------------------------
        # TIP
        # React Select 1
        # -------------------------------------------------

        self._select_dropdown(
            1,
            "Uređeno"
        )

        # -------------------------------------------------
        # ORGANIZACIONA JEDINICA
        # React Select 2
        # -------------------------------------------------

        self._select_dropdown(
            2,
            "Direkcija"
        )

        # -------------------------------------------------
        # KONTO
        # React Select 3
        # -------------------------------------------------

        self._select_dropdown(
            3,
            "UPISANE A NEUPLAĆENE AKCIJE"
        )

        # -------------------------------------------------
        # MAGACIONER
        # React Select 4
        #
        # OVO JE GLAVNA IZMENA.
        # Više ne klikćemo CSS strelicu koja je otvarala Konto.
        # -------------------------------------------------

        self._select_dropdown(
            4,
            magacioner_option
        )

        # -------------------------------------------------
        # ULICA
        # -------------------------------------------------

        inputs.nth(3).click()
        inputs.nth(3).fill(ulica)

        # -------------------------------------------------
        # GRAD
        # -------------------------------------------------

        inputs.nth(5).click()
        inputs.nth(5).fill(grad)

        # -------------------------------------------------
        # FINALNA PROVERA
        # -------------------------------------------------

        expect(
            sifra_input
        ).to_have_value(sifra)

        expect(
            naziv_input
        ).to_have_value(naziv)

        print("Šifra magacina:", sifra)
        print("Naziv magacina:", naziv)
        print("Magacioner:", magacioner_option)

        # -------------------------------------------------
        # SAČUVAJ
        # -------------------------------------------------

        self.page.get_by_role(
            "button",
            name="Sačuvaj"
        ).click()

        # Ne nastavljamo na Artikal dok se forma
        # Magacina stvarno ne zatvori.
        expect(
            heading
        ).to_be_hidden(timeout=15000)

        # ERP u Artiklu prikazuje:
        # 123456 - AUT-MAG-123456
        return f"{sifra} - {naziv}"