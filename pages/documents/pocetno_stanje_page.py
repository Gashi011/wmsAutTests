import re

from playwright.sync_api import Page, expect


class PocetnoStanjePage:
    def __init__(self, page: Page):
        self.page = page

    # =====================================================
    # OTVARANJE POČETNOG STANJA
    # =====================================================

    def open(self):
        pocetna_stanja_section = self.page.get_by_text(
            re.compile(r"^Dokumenti početnih stanja")
        )

        link = self.page.get_by_role(
            "link",
            name="Početno stanje",
            exact=True,
        )

        if not link.is_visible():
            expect(pocetna_stanja_section).to_be_visible(timeout=10000)

            pocetna_stanja_section.click()

        expect(link).to_be_visible(timeout=10000)

        link.click()

        heading = self.page.get_by_role(
            "heading",
            name="Dokumenti / Početno stanje",
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True,
        )

        expect(create_button).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # DROPDOWN HELPER
    # =====================================================

    def _select_dropdown(
        self,
        index: int,
        option_name: str,
    ):
        dropdowns = self.page.locator("input[id^='react-select-'][id$='-input']")

        dropdown = dropdowns.nth(index)

        expect(dropdown).to_be_visible(timeout=10000)

        self.page.keyboard.press("Escape")

        dropdown.click()

        option = self.page.get_by_role(
            "option",
            name=re.compile(
                re.escape(option_name),
                re.IGNORECASE,
            ),
        )

        expect(option).to_be_visible(timeout=10000)

        option.click()

        self.page.wait_for_timeout(300)

    # =====================================================
    # KREIRANJE I POTVRĐIVANJE POČETNOG STANJA
    # =====================================================

    def create_and_confirm(
        self,
        warehouse_name: str,
        employee_name: str,
        article_name: str,
        quantity: str,
        holder_type: str = "Magacin",
    ):
        self.open()

        # =====================================================
        # KREIRAJ
        # =====================================================

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True,
        )

        expect(create_button).to_be_visible(timeout=10000)

        create_button.click()

        self.page.wait_for_timeout(300)

        # =====================================================
        # TIP NOSIOCA ZALIHA
        # =====================================================

        select_placeholder = (
            self.page.locator("div")
            .filter(has_text=re.compile(r"^Izaberite\.\.\.$"))
            .first
        )

        expect(select_placeholder).to_be_visible(timeout=10000)

        select_placeholder.click()

        self._select_dropdown(
            index=0,
            option_name=holder_type,
        )

        print(f"\nIzabran tip nosioca zaliha: {holder_type}")

        # =====================================================
        # NOSILAC ZALIHA
        # =====================================================

        self._select_dropdown(
            index=1,
            option_name=warehouse_name,
        )

        print(f"Izabran nosilac zaliha: {warehouse_name}")

        # =====================================================
        # MAGACIONER - SAMO ZA MAGACIN
        # =====================================================

        if holder_type == "Magacin":

            self._select_dropdown(
                index=2,
                option_name=employee_name,
            )

            print(f"Izabran magacioner: {employee_name}")

        else:

            print(f"INFO - Magacioner nije potreban " f"za tip: {holder_type}")

        # =====================================================
        # SAČUVAJ ZAGLAVLJE
        # =====================================================

        save_button = self.page.get_by_role(
            "button",
            name="Sačuvaj",
            exact=True,
        )

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        self.page.wait_for_timeout(500)

        print("\nZaglavlje Početnog stanja sačuvano.")

        # =====================================================
        # STAVKE
        # =====================================================

        items_tab = self.page.get_by_test_id("iui-tab-items")

        expect(items_tab).to_be_visible(timeout=10000)

        items_tab.click()

        add_item = self.page.get_by_role("table").get_by_text(
            "Dodaj stavku",
            exact=True,
        )

        expect(add_item).to_be_visible(timeout=10000)

        add_item.click()

        # =====================================================
        # ARTIKAL
        # =====================================================

        article_dropdown = self.page.locator(".css-1lx7dxn").first

        expect(article_dropdown).to_be_visible(timeout=10000)

        article_dropdown.click()

        article_option = self.page.get_by_role(
            "option",
            name=re.compile(
                re.escape(article_name),
                re.IGNORECASE,
            ),
        )

        expect(article_option).to_be_visible(timeout=10000)

        article_option.click()

        # =====================================================
        # KOLIČINA
        # =====================================================

        quantity_input = self.page.get_by_role(
            "textbox",
            name="Količina",
        )

        expect(quantity_input).to_be_visible(timeout=10000)

        quantity_input.click()

        quantity_input.fill(quantity)

        actual_quantity = quantity_input.input_value()

        normalized_quantity = actual_quantity.replace(".", "").replace(" ", "")

        assert normalized_quantity == quantity, (
            f"Očekivana količina: {quantity}, " f"prikazana količina: {actual_quantity}"
        )

        print(f"\nKoličina uspešno uneta: {actual_quantity}")

        # =====================================================
        # SNIMI STAVKU
        # =====================================================

        item_save_button = self.page.locator(".flex.center > button").first

        expect(item_save_button).to_be_visible(timeout=10000)

        item_save_button.click()

        self.page.wait_for_timeout(500)

        print(
            f"\nStavka Početnog stanja sačuvana:"
            f"\nArtikal: {article_name}"
            f"\nKoličina: {quantity}"
        )

        # =====================================================
        # POTVRDI DOKUMENT
        # =====================================================

        actions = self.page.get_by_role(
            "button",
            name="Akcije",
            exact=True,
        )

        expect(actions).to_be_visible(timeout=10000)

        actions.click()

        confirm_action = self.page.get_by_text(
            "Potvrdi",
            exact=True,
        )

        expect(confirm_action).to_be_visible(timeout=10000)

        confirm_action.click()

        confirm_button = self.page.get_by_role(
            "button",
            name="Potvrdi",
            exact=True,
        )

        expect(confirm_button).to_be_visible(timeout=10000)

        confirm_button.click()

        self.page.wait_for_timeout(700)

        # =====================================================
        # ZAVRŠNI ISPIS
        # =====================================================

        print(
            f"\nPočetno stanje potvrđeno:"
            f"\nTip nosioca zaliha: {holder_type}"
            f"\nNosilac zaliha: {warehouse_name}"
            f"\nArtikal: {article_name}"
            f"\nKoličina: {quantity}"
        )

        if holder_type == "Magacin":
            print(f"Magacioner: {employee_name}")
