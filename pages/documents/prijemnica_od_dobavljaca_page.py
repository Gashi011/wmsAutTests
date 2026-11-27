import re
from datetime import datetime

from playwright.sync_api import Page, expect


class PrijemnicaOdDobavljacaPage:
    def __init__(self, page: Page):
        self.page = page

    # =====================================================
    # OTVARANJE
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
            name="Prijemnica od dobavljača",
            exact=True,
        )

        expect(link).to_be_visible(timeout=10000)

        link.click()

    # =====================================================
    # DROPDOWN HELPER
    # =====================================================

    def _select_active_dropdown(
        self,
        index: int,
        option_text: str,
        exact: bool = False,
    ):
        dropdowns = self.page.locator(
            "input[role='combobox']" ":not([disabled]):visible"
        )

        count = dropdowns.count()

        print(
            f"\nAktivnih dropdown-a: {count}"
            f"\nKoristim dropdown index {index}: "
            f"{option_text}"
        )

        if index >= count:
            raise AssertionError(
                f"Tražen dropdown index {index}, "
                f"ali postoji samo {count} aktivnih dropdown-a."
            )

        dropdown = dropdowns.nth(index)

        expect(dropdown).to_be_visible(timeout=10000)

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
    # DATUMI
    # =====================================================

    def _set_dates_to_today(self):
        calendar_buttons = self.page.locator(".calendar-btn:visible")

        count = calendar_buttons.count()

        print(f"\nBroj datumskih polja: {count}")

        today = datetime.now().day

        # Codegen pokazuje 3 datumska polja.
        date_fields_to_set = min(count, 3)

        for index in range(date_fields_to_set):
            calendar_buttons = self.page.locator(".calendar-btn:visible")

            calendar_buttons.nth(index).click()

            today_button = self.page.get_by_role(
                "button",
                name=re.compile(rf"^{today}\."),
            ).first

            expect(today_button).to_be_visible(timeout=5000)

            today_button.click()

            self.page.wait_for_timeout(200)

        print("\nDatumi postavljeni na današnji datum.")

    # =====================================================
    # KREIRANJE DOKUMENTA
    # =====================================================

    def create_and_confirm(
        self,
        warehouse_name: str,
        employee_name: str,
        article_name: str,
        quantity: str,
        supplier_name: str,
        invoice_number: str,
        dispatch_number: str,
        note: str = "AUT prijemnica",
    ):
        self.open()

        # =================================================
        # KREIRAJ
        # =================================================

        heading = self.page.get_by_role(
            "heading",
            name=re.compile(
                r"Prijemnica od dobavljača",
                re.IGNORECASE,
            ),
        )

        # Ako je forma već otvorena, ne klikćemo ništa ponovo.
        if heading.count() > 0 and heading.first.is_visible():
            print("\nForma Prijemnice od dobavljača " "je već otvorena.")

        else:
            create_button = self.page.get_by_role(
                "button",
                name="Kreiraj",
                exact=True,
            )

            if create_button.count() > 0:
                expect(create_button).to_be_visible(timeout=10000)

                create_button.click()

            else:
                # Codegen za ovaj ekran koristi iui-button.
                # Uzimamo samo dugme koje NIJE Akcije ili Sačuvaj.
                create_button = (
                    self.page.get_by_test_id("iui-button")
                    .filter(has_not_text=re.compile(r"^(Akcije|Sačuvaj)$"))
                    .first
                )

                expect(create_button).to_be_visible(timeout=10000)

                create_button.click()

        # =================================================
        # PROVERA FORME
        # =================================================

        heading = self.page.get_by_role(
            "heading",
            name=re.compile(
                r"Prijemnica od dobavljača",
                re.IGNORECASE,
            ),
        ).first

        expect(heading).to_be_visible(timeout=10000)

        print("\nForma Prijemnice od dobavljača otvorena.")

        print(f"URL: {self.page.url}")

        print("\nForma Prijemnice od dobavljača otvorena.")

        # =================================================
        # OSNOVNO
        # =================================================

        # Tip nosioca zaliha
        self._select_active_dropdown(
            index=0,
            option_text="Magacin",
            exact=True,
        )

        # Magacin
        self._select_active_dropdown(
            index=1,
            option_text=warehouse_name,
        )

        # Magacioner
        self._select_active_dropdown(
            index=2,
            option_text=employee_name,
        )

        # Dobavljač
        self._select_active_dropdown(
            index=3,
            option_text=supplier_name,
        )

        # =================================================
        # BROJ FAKTURE
        # =================================================

        text_inputs = self.page.get_by_test_id("iui-text-input")

        invoice_input = text_inputs.nth(1)

        expect(invoice_input).to_be_visible(timeout=10000)

        invoice_input.fill(invoice_number)

        print(f"\nBroj fakture: {invoice_number}")

        # =================================================
        # DATUMI
        # =================================================

        self._set_dates_to_today()

        # =================================================
        # BROJ OTPREMNICE
        # =================================================

        text_inputs = self.page.get_by_test_id("iui-text-input")

        dispatch_input = text_inputs.nth(2)

        expect(dispatch_input).to_be_visible(timeout=10000)

        dispatch_input.fill(dispatch_number)

        print(f"Broj otpremnice: {dispatch_number}")

        # =================================================
        # POREKLO / VRSTA
        # =================================================

        self._select_active_dropdown(
            index=4,
            option_text="Sopstveno",
            exact=True,
        )

        # =================================================
        # NAPOMENA
        # =================================================

        text_inputs = self.page.get_by_test_id("iui-text-input")

        note_input = text_inputs.nth(3)

        expect(note_input).to_be_visible(timeout=10000)

        note_input.fill(note)

        # =================================================
        # SAČUVAJ OSNOVNO
        # =================================================

        save_button = self.page.get_by_role(
            "button",
            name="Sačuvaj",
            exact=True,
        )

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        self.page.wait_for_timeout(500)

        document_url = self.page.url

        print("\nPrijemnica od dobavljača kreirana.")

        print(f"URL: {document_url}")

        # =================================================
        # STAVKE
        # =================================================

        items_tab = self.page.get_by_test_id("iui-tab-items")

        expect(items_tab).to_be_visible(timeout=10000)

        items_tab.click()

        add_item = (
            self.page.get_by_role("table")
            .locator("div")
            .filter(has_text=re.compile(r"^Dodaj stavku$"))
        )

        expect(add_item).to_be_visible(timeout=10000)

        add_item.click()

        # =================================================
        # ARTIKAL
        # =================================================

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

        save_item_button = self.page.locator(".flex.center > button").first

        expect(save_item_button).to_be_visible(timeout=10000)

        save_item_button.click()

        self.page.wait_for_timeout(400)

        print(
            f"\nStavka prijemnice sačuvana:"
            f"\nArtikal: {article_name}"
            f"\nKoličina: {quantity}"
        )

        # =================================================
        # SAČUVAJ DOKUMENT POSLE PROMENE STAVKI
        # =================================================

        save_document = self.page.get_by_role(
            "button",
            name="Sačuvaj",
            exact=True,
        )

        if save_document.count() > 0:
            expect(save_document).to_be_visible(timeout=10000)

            save_document.click()

            self.page.wait_for_timeout(400)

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

        self.page.wait_for_timeout(500)

        print("\nASSERT OK - Prijemnica od dobavljača potvrđena.")

        return document_url
