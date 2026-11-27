import re

from playwright.sync_api import Page, expect


class VisakPage:
    def __init__(self, page: Page):
        self.page = page

    # =====================================================
    # OTVARANJE VIŠKA
    # =====================================================

    def open(self):
        incoming_documents = self.page.get_by_text(
            "Ulazna dokumenta",
            exact=True,
        )

        expect(incoming_documents).to_be_visible(timeout=10000)

        incoming_documents.click()

        link = self.page.get_by_role(
            "link",
            name="Višak",
            exact=True,
        )

        expect(link).to_be_visible(timeout=10000)

        link.click()

        self.page.wait_for_timeout(300)

    # =====================================================
    # AKTIVNI DROPDOWN
    # =====================================================

    def _select_active_dropdown(
        self,
        index: int,
        option_text: str,
        exact: bool = False,
    ):
        dropdowns = self.page.locator("input[role='combobox']:not([disabled]):visible")

        count = dropdowns.count()

        print(f"\nAktivnih dropdown-a: {count}")

        if count <= index:
            raise AssertionError(
                f"Dropdown index {index} ne postoji. " f"Aktivnih dropdown-a: {count}"
            )

        dropdown = dropdowns.nth(index)

        expect(dropdown).to_be_visible(timeout=10000)

        print(f"Koristim dropdown index {index}: " f"{option_text}")

        dropdown.click()

        if exact:
            option = self.page.get_by_role(
                "option",
                name=option_text,
                exact=True,
            )

        else:
            option = self.page.get_by_role(
                "option",
                name=re.compile(
                    re.escape(option_text),
                    re.IGNORECASE,
                ),
            )

        expect(option.first).to_be_visible(timeout=10000)

        option.first.click()

        self.page.wait_for_timeout(300)

        print(f"Izabrana opcija: {option_text}")

    # =====================================================
    # BROJ DOKUMENTA
    # =====================================================

    def _try_get_document_number(self):
        heading = self.page.get_by_role("heading")

        for index in range(heading.count()):
            try:
                text = heading.nth(index).inner_text()
            except Exception:
                continue

            match = re.search(
                r"MAG[A-ZČĆŠĐŽ]+-\d+/\d{4}",
                text,
                re.IGNORECASE,
            )

            if match:
                return match.group(0)

        return None

    # =====================================================
    # KREIRANJE I POTVRDA
    # =====================================================

    def create_and_confirm(
        self,
        warehouse_name: str,
        employee_name: str,
        article_name: str,
        quantity: str,
        internal_number: str,
        note: str = "AUT višak",
    ):
        self.open()

        # =================================================
        # KREIRAJ
        # =================================================

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True,
        )

        if create_button.count() > 0 and create_button.first.is_visible():
            create_button.first.click()

        else:
            fallback_create = self.page.get_by_test_id("iui-button").first

            expect(fallback_create).to_be_visible(timeout=10000)

            fallback_create.click()

        self.page.wait_for_timeout(500)

        print("\nForma Viška otvorena.")

        # =================================================
        # TIP NOSIOCA ZALIHA
        # =================================================

        self._select_active_dropdown(
            index=0,
            option_text="Magacin",
            exact=True,
        )

        # =================================================
        # MAGACIN
        # =================================================

        self._select_active_dropdown(
            index=1,
            option_text=warehouse_name,
        )

        # =================================================
        # MAGACIONER
        # =================================================

        self._select_active_dropdown(
            index=2,
            option_text=employee_name,
        )

        # =================================================
        # BROJ
        # =================================================

        text_inputs = self.page.get_by_test_id("iui-text-input")

        number_input = text_inputs.nth(1)

        expect(number_input).to_be_visible(timeout=10000)

        number_input.fill(internal_number)

        print(f"\nBroj Viška: {internal_number}")

        # =================================================
        # NAPOMENA
        # =================================================

        text_inputs = self.page.get_by_test_id("iui-text-input")

        note_input = text_inputs.nth(2)

        expect(note_input).to_be_visible(timeout=10000)

        note_input.fill(note)

        # =================================================
        # SAČUVAJ DOKUMENT
        # =================================================

        save_button = self.page.get_by_role(
            "button",
            name="Sačuvaj",
            exact=True,
        )

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        self.page.wait_for_timeout(700)

        document_url = self.page.url

        document_number = self._try_get_document_number()

        print("\nVišak sačuvan.")

        print(f"URL: {document_url}")

        if document_number:
            print(f"Broj dokumenta Višak: " f"{document_number}")

        # =================================================
        # STAVKE
        # =================================================

        items_tab = self.page.get_by_test_id("iui-tab-items")

        expect(items_tab).to_be_visible(timeout=10000)

        items_tab.click()

        self.page.wait_for_timeout(300)

        add_item = (
            self.page.get_by_role("table")
            .locator("div")
            .filter(
                has_text=re.compile(
                    r"^Dodaj stavku$",
                    re.IGNORECASE,
                )
            )
        )

        expect(add_item).to_be_visible(timeout=10000)

        add_item.click()

        self.page.wait_for_timeout(300)

        # =================================================
        # ARTIKAL
        # =================================================

        article_selector = (
            self.page.locator("div")
            .filter(has_text=re.compile(r"^Izaberite\.\.\.$"))
            .nth(1)
        )

        # Fallback na Codegen locator ako gornji
        # nije prisutan na ovoj formi.
        if article_selector.count() == 0 or not article_selector.is_visible():
            article_selector = self.page.locator(".css-1lx7dxn").first

        expect(article_selector).to_be_visible(timeout=10000)

        article_selector.click()

        article_option = self.page.get_by_role(
            "option",
            name=re.compile(
                re.escape(article_name),
                re.IGNORECASE,
            ),
        )

        expect(article_option.first).to_be_visible(timeout=10000)

        article_option.first.click()

        # =================================================
        # KOLIČINA
        # =================================================

        quantity_input = self.page.get_by_role(
            "textbox",
            name="Količina",
            exact=True,
        )

        expect(quantity_input).to_be_visible(timeout=10000)

        quantity_input.fill(quantity)

        # =================================================
        # SAČUVAJ STAVKU
        # =================================================

        save_item = self.page.locator(".flex.center > button").first

        expect(save_item).to_be_visible(timeout=10000)

        save_item.click()

        self.page.wait_for_timeout(500)

        print("\nStavka Viška sačuvana:")

        print(f"Artikal: {article_name}")

        print(f"Količina: {quantity}")

        # =================================================
        # POTVRDI
        # =================================================

        actions = self.page.get_by_role(
            "button",
            name="Akcije",
            exact=True,
        )

        expect(actions).to_be_visible(timeout=10000)

        actions.click()

        menu = self.page.get_by_test_id("iui-menu-container")

        if menu.count() > 0 and menu.first.is_visible():
            confirm_action = menu.get_by_text(
                "Potvrdi",
                exact=True,
            )

        else:
            confirm_action = self.page.get_by_text(
                "Potvrdi",
                exact=True,
            ).first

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

        print("\nASSERT OK - Višak potvrđen.")

        if not document_number:
            document_number = self._try_get_document_number()

        return {
            "url": document_url,
            "document_number": document_number,
        }
