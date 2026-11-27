import re

from playwright.sync_api import Page, expect


class PocetnoStanjePage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        pocetna_stanja_section = self.page.get_by_text(
            re.compile(r"^Dokumenti po\u010detnih stanja")
        )

        link = self.page.get_by_role(
            "link",
            name="Po\u010detno stanje",
            exact=True
        )

        if not link.is_visible():
            expect(
                pocetna_stanja_section
            ).to_be_visible(timeout=10000)

            pocetna_stanja_section.click()

        expect(
            link
        ).to_be_visible(timeout=10000)

        link.click()

        heading = self.page.get_by_role(
            "heading",
            name="Dokumenti / Po\u010detno stanje",
            exact=True
        )

        expect(
            heading
        ).to_be_visible(timeout=10000)

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True
        )

        expect(
            create_button
        ).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    def _select_dropdown(
        self,
        index: int,
        option_name: str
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

        self.page.wait_for_timeout(300)

    def create_and_confirm(
        self,
        warehouse_name: str,
        employee_name: str,
        article_name: str,
        quantity: str
    ):
        self.open()

        # =====================================================
        # KREIRAJ
        # =====================================================

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True
        )

        expect(
            create_button
        ).to_be_visible(timeout=10000)

        create_button.click()

        self.page.wait_for_timeout(300)

        # =====================================================
        # TIP = MAGACIN
        # =====================================================

        select_placeholder = self.page.locator(
            "div"
        ).filter(
            has_text=re.compile(r"^Izaberite\.\.\.$")
        ).first

        expect(
            select_placeholder
        ).to_be_visible(timeout=10000)

        select_placeholder.click()

        self._select_dropdown(
            index=0,
            option_name="Magacin"
        )

        # =====================================================
        # MAGACIN
        # =====================================================

        self._select_dropdown(
            index=1,
            option_name=warehouse_name
        )

        # =====================================================
        # MAGACIONER
        # =====================================================

        self._select_dropdown(
            index=2,
            option_name=employee_name
        )

        # =====================================================
        # SAČUVAJ ZAGLAVLJE
        # =====================================================

        save_button = self.page.get_by_role(
            "button",
            name="Sa\u010duvaj",
            exact=True
        )

        expect(
            save_button
        ).to_be_visible(timeout=10000)

        save_button.click()

        self.page.wait_for_timeout(500)

        # =====================================================
        # STAVKE
        # =====================================================

        items_tab = self.page.get_by_test_id(
            "iui-tab-items"
        )

        expect(
            items_tab
        ).to_be_visible(timeout=10000)

        items_tab.click()

        add_item = self.page.get_by_role(
            "table"
        ).get_by_text(
            "Dodaj stavku",
            exact=True
        )

        expect(
            add_item
        ).to_be_visible(timeout=10000)

        add_item.click()

        # =====================================================
        # ARTIKAL
        # =====================================================

        article_dropdown = self.page.locator(
            ".css-1lx7dxn"
        ).first

        expect(
            article_dropdown
        ).to_be_visible(timeout=10000)

        article_dropdown.click()

        article_option = self.page.get_by_role(
            "option",
            name=re.compile(
                re.escape(article_name),
                re.IGNORECASE
            )
        )

        expect(
            article_option
        ).to_be_visible(timeout=10000)

        article_option.click()

        # =====================================================
        # KOLIČINA
        # =====================================================

        quantity_input = self.page.get_by_role(
            "textbox",
            name="Koli\u010dina"
        )

        expect(
            quantity_input
        ).to_be_visible(timeout=10000)

        quantity_input.click()
        quantity_input.fill(quantity)

        actual_quantity = quantity_input.input_value()

        normalized_quantity = (
            actual_quantity
            .replace(".", "")
            .replace(" ", "")
        )

        assert normalized_quantity == quantity, (
            f"O\u010dekivana koli\u010dina: {quantity}, "
            f"prikazana koli\u010dina: {actual_quantity}"
        )

        print(
            f"\nKoli\u010dina uspe\u0161no uneta: {actual_quantity}"
        )

        # =====================================================
        # SNIMI STAVKU
        # =====================================================

        item_save_button = self.page.locator(
            ".flex.center > button"
        ).first

        expect(
            item_save_button
        ).to_be_visible(timeout=10000)

        item_save_button.click()

        self.page.wait_for_timeout(500)

        # =====================================================
        # POTVRDI DOKUMENT
        # =====================================================

        actions = self.page.get_by_role(
            "button",
            name="Akcije",
            exact=True
        )

        expect(
            actions
        ).to_be_visible(timeout=10000)

        actions.click()

        confirm_action = self.page.get_by_text(
            "Potvrdi",
            exact=True
        )

        expect(
            confirm_action
        ).to_be_visible(timeout=10000)

        confirm_action.click()

        confirm_button = self.page.get_by_role(
            "button",
            name="Potvrdi",
            exact=True
        )

        expect(
            confirm_button
        ).to_be_visible(timeout=10000)

        confirm_button.click()

        self.page.wait_for_timeout(700)

        print(
            f"\nPo\u010detno stanje potvr\u0111eno:"
            f"\nMagacin: {warehouse_name}"
            f"\nMagacioner: {employee_name}"
            f"\nArtikal: {article_name}"
            f"\nKoli\u010dina: {quantity}"
        )