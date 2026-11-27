import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class ArtikliPage:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE ARTIKALA
    # =====================================================

    def open(self):
        self.navigation.open_codebook("Artikli")

        heading = self.page.get_by_role(
            "heading",
            name="Artikli",
            exact=True
        )

        expect(
            heading
        ).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # DROPDOWN HELPER
    # =====================================================

    def _select_dropdown(
        self,
        index: int,
        option_name: str,
        search_text: str = None,
        exact: bool = False
    ):
        dropdowns = self.page.locator(
            "input[id^='react-select-'][id$='-input']"
        )

        dropdown = dropdowns.nth(index)

        expect(
            dropdown
        ).to_be_visible(timeout=10000)

        self.page.keyboard.press("Escape")

        dropdown.click()

        if search_text:
            dropdown.fill(search_text)

        listbox = self.page.get_by_role(
            "listbox"
        )

        expect(
            listbox
        ).to_be_visible(timeout=10000)

        if exact:
            option = self.page.get_by_role(
                "option",
                name=option_name,
                exact=True
            )

        else:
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

        try:
            expect(
                listbox
            ).to_be_hidden(timeout=3000)

        except AssertionError:
            self.page.keyboard.press("Escape")

        expect(
            listbox
        ).to_be_hidden(timeout=5000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # PROVERA DA LI POSTOJI POLJE KONTO
    # =====================================================

    def _has_konto_field(self):
        konto_label = self.page.get_by_text(
            re.compile(r"^Konto\s*\*?$")
        )

        if konto_label.count() == 0:
            return False

        for index in range(konto_label.count()):
            if konto_label.nth(index).is_visible():
                return True

        return False

    # =====================================================
    # KREIRANJE ARTIKLA
    # =====================================================

    def create_article(
        self,
        sifra: str,
        naziv: str,
        magacin: str
    ):
        self.open()

        # =================================================
        # KREIRAJ
        # =================================================

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True
        )

        expect(
            create_button
        ).to_be_visible(timeout=10000)

        create_button.click()

        heading = self.page.get_by_role(
            "heading",
            name="Artikal / Dodaj artikal"
        )

        expect(
            heading
        ).to_be_visible(timeout=10000)

        inputs = self.page.get_by_test_id(
            "iui-text-input"
        )

        # =================================================
        # ŠIFRA
        # =================================================

        sifra_input = inputs.first

        sifra_input.click()
        sifra_input.fill(sifra)

        expect(
            sifra_input
        ).to_have_value(sifra)

        # =================================================
        # NAZIV
        # =================================================

        naziv_input = inputs.nth(2)

        naziv_input.click()
        naziv_input.fill(naziv)

        expect(
            naziv_input
        ).to_have_value(naziv)

        # =================================================
        # PDV
        # =================================================

        self._select_dropdown(
            index=0,
            option_name="20%",
            exact=True
        )

        # =================================================
        # NAZIV MAGACINA
        # =================================================

        if " - " in magacin:
            warehouse_name = magacin.split(
                " - ",
                1
            )[1]

        else:
            warehouse_name = magacin

        # =================================================
        # MAGACINI
        # =================================================

        self._select_dropdown(
            index=1,
            option_name=warehouse_name
        )

        # =================================================
        # MAGACIN ZA ŠIFRIRANJE
        # =================================================

        self._select_dropdown(
            index=2,
            option_name=warehouse_name
        )

        # =================================================
        # KONTO - OPCIONO POLJE
        # =================================================

        self.page.wait_for_timeout(300)

        has_konto = self._has_konto_field()

        if has_konto:
            print(
                "\nINFO - Polje Konto je prisutno na formi artikla."
            )

            self._select_dropdown(
                index=3,
                option_name="UPISANE A NEUPLAĆENE AKCIJE"
            )

            unit_dropdown_index = 4

        else:
            print(
                "\nINFO - Polje Konto nije prisutno na formi artikla."
            )

            unit_dropdown_index = 3

        # =================================================
        # JEDINICA MERE
        # =================================================

        self.page.wait_for_timeout(300)

        self._select_dropdown(
            index=unit_dropdown_index,
            option_name="Kom",
            search_text="kom",
            exact=True
        )

        # =================================================
        # FINALNE PROVERE
        # =================================================

        expect(
            sifra_input
        ).to_have_value(sifra)

        expect(
            naziv_input
        ).to_have_value(naziv)

        print(
            f"\nŠifra artikla: {sifra}"
        )

        print(
            f"Naziv artikla: {naziv}"
        )

        print(
            f"Magacin artikla: {warehouse_name}"
        )

        # =================================================
        # SAČUVAJ
        # =================================================

        self.page.get_by_role(
            "button",
            name="Sačuvaj"
        ).click()

        expect(
            heading
        ).to_be_hidden(timeout=15000)

        return naziv

    # =====================================================
    # OTVARANJE POSTOJEĆEG ARTIKLA
    # =====================================================

    def open_article(
        self,
        article_name: str
    ):
        self.open()

        article = self.page.get_by_text(
            article_name,
            exact=True
        ).first

        expect(
            article
        ).to_be_visible(timeout=10000)

        article.click()

        heading = self.page.get_by_role(
            "heading",
            name=f"Artikal / {article_name}",
            exact=True
        )

        expect(
            heading
        ).to_be_visible(timeout=10000)

    # =====================================================
    # ASSERT - ZALIHE
    # =====================================================

    def assert_stock(
        self,
        article_name: str,
        warehouse_display: str,
        quantity: str
    ):
        self.open_article(
            article_name
        )

        stock_tab = self.page.get_by_test_id(
            "iui-tab-supply"
        )

        expect(
            stock_tab
        ).to_be_visible(timeout=10000)

        stock_tab.click()

        warehouse_row = self.page.get_by_role(
            "row"
        ).filter(
            has_text=warehouse_display
        ).first

        expect(
            warehouse_row
        ).to_be_visible(timeout=10000)

        expect(
            warehouse_row
        ).to_contain_text(
            warehouse_display
        )

        expect(
            warehouse_row
        ).to_contain_text(
            "Skladište – zaliha"
        )

        expect(
            warehouse_row
        ).to_contain_text(
            "Kom"
        )

        expect(
            warehouse_row
        ).to_contain_text(
            quantity
        )

        print(
            f"\nASSERT OK - Zalihe:"
            f"\nMagacin: {warehouse_display}"
            f"\nJedinica mere: Kom"
            f"\nStanje: {quantity}"
        )

    # =====================================================
    # ASSERT - ROBNA KARTICA
    # =====================================================

    def assert_stock_history(
        self,
        warehouse_display: str,
        quantity: str
    ):
        history_tab = self.page.get_by_test_id(
            "iui-tab-stockHistory"
        )

        expect(
            history_tab
        ).to_be_visible(timeout=10000)

        history_tab.click()

        warehouse_group = self.page.get_by_text(
            re.compile(
                re.escape(warehouse_display),
                re.IGNORECASE
            )
        ).first

        expect(
            warehouse_group
        ).to_be_visible(timeout=10000)

        document_row = self.page.get_by_role(
            "row"
        ).filter(
            has_text="Početno stanje"
        ).first

        expect(
            document_row
        ).to_be_visible(timeout=10000)

        document_number = document_row.get_by_text(
            re.compile(
                r"MAGPS-\d+/\d{4}"
            )
        )

        expect(
            document_number
        ).to_be_visible(timeout=10000)

        expect(
            document_row
        ).to_contain_text(
            "Početno stanje"
        )

        expect(
            document_row
        ).to_contain_text(
            "Skladište – zaliha"
        )

        expect(
            document_row
        ).to_contain_text(
            quantity
        )

        expect(
            document_row
        ).to_contain_text(
            "0,00"
        )

        print(
            f"\nASSERT OK - Robna kartica:"
            f"\nDokument: MAGPS-*"
            f"\nTip: Početno stanje"
            f"\nUlaz: {quantity}"
            f"\nIzlaz: 0,00"
            f"\nSaldo: {quantity}"
        )