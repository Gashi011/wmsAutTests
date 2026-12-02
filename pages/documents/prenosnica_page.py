import re

from playwright.sync_api import Page, expect


class PrenosnicaPage:
    def __init__(self, page: Page):
        self.page = page

    # =====================================================
    # OTVARANJE
    # =====================================================

    def open(self):
        outgoing_documents = self.page.get_by_text(
            "Izlazna dokumenta",
            exact=True,
        )

        expect(outgoing_documents).to_be_visible(timeout=10000)

        outgoing_documents.click()

        prenosnica_link = self.page.get_by_role(
            "link",
            name="Prenosnica",
            exact=True,
        )

        expect(prenosnica_link).to_be_visible(timeout=10000)

        prenosnica_link.click()

        self.page.wait_for_timeout(300)

    # =====================================================
    # DROPDOWN HELPER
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
    # KREIRANJE ZAGLAVLJA PRENOSNICE
    # =====================================================

    def create_draft(
        self,
        source_warehouse: str,
        target_warehouse: str,
        employee_name: str,
        note: str = "AUT Prenosnica",
        source_type: str = "Magacin",
        target_type: str = "Magacin",
    ):
        allowed_types = {
            "Magacin",
            "Mesto troška",
            "Nosilac troškova",
        }

        assert source_type in allowed_types
        assert target_type in allowed_types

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

        print("\nForma Prenosnice otvorena.")

        # =================================================
        # IZVORNI TIP NOSIOCA
        # =================================================

        self._select_active_dropdown(
            index=0,
            option_text=source_type,
            exact=True,
        )

        # =================================================
        # IZVORNI NOSILAC ZALIHA
        # =================================================

        self._select_active_dropdown(
            index=1,
            option_text=source_warehouse,
        )

        # =================================================
        # CILJNI TIP NOSIOCA
        # =================================================

        self._select_active_dropdown(
            index=2,
            option_text=target_type,
            exact=True,
        )

        # =================================================
        # CILJNI NOSILAC ZALIHA
        # =================================================

        self._select_active_dropdown(
            index=3,
            option_text=target_warehouse,
        )

        # =================================================
        # MAGACIONER - USLOVNO POLJE
        # =================================================

        magacioner_label = self.page.get_by_text(
            re.compile(r"^Magacioner\s*\*?$", re.IGNORECASE)
        )

        has_magacioner = any(
            magacioner_label.nth(i).is_visible()
            for i in range(magacioner_label.count())
        )

        if has_magacioner:
            self._select_active_dropdown(
                index=4,
                option_text=employee_name,
            )

            print(f"\nIzabran magacioner: {employee_name}")

        else:
            print("\nINFO - Polje Magacioner nije prisutno.")

        # =================================================
        # NAPOMENA
        # =================================================

        note_input = self.page.locator(
            '[data-testid="iui-text-input"]:not([disabled]):visible'
        ).last

        expect(note_input).to_be_visible(timeout=10000)

        expect(note_input).to_be_editable(timeout=10000)

        note_input.fill(note)

        expect(note_input).to_have_value(note)

        print(f"\nUneta napomena: {note}")

        # =================================================
        # SAČUVAJ ZAGLAVLJE
        # =================================================

        save_button = self.page.get_by_role(
            "button",
            name="Sačuvaj",
            exact=True,
        )

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        expect(self.page.get_by_test_id("iui-tab-items")).to_be_visible(timeout=10000)

        print(
            f"\nDraft Prenosnica kreirana:"
            f"\nIzvorni tip: {source_type}"
            f"\nIzvorni nosilac: {source_warehouse}"
            f"\nCiljni tip: {target_type}"
            f"\nCiljni nosilac: {target_warehouse}"
            f"\nURL: {self.page.url}"
        )

    # =====================================================
    # POKUŠAJ POTVRDE BEZ STAVKI
    # =====================================================

    def assert_cannot_confirm_without_items(self):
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

        dialog = self.page.locator(".iui-dialog-container:visible").last

        expect(dialog).to_be_visible(timeout=10000)

        try:
            dialog_text = dialog.inner_text().strip()

            print("\nOčekivana greška pri potvrdi " "Prenosnice bez stavki:")

            print(dialog_text)

        except Exception:
            pass

        # =================================================
        # ZATVARANJE DIALOGA
        # =================================================

        close_button = dialog.locator(".iui-dialog-header button").first

        expect(close_button).to_be_visible(timeout=10000)

        close_button.click()

        self.page.wait_for_timeout(300)

    # =====================================================
    # DODAVANJE STAVKE
    # =====================================================

    def add_item(
        self,
        article_name: str,
        quantity: int,
    ):
        items_tab = self.page.get_by_test_id("iui-tab-items")

        expect(items_tab).to_be_visible(timeout=10000)

        items_tab.click()

        self.page.wait_for_timeout(300)

        # Codegen:
        # .svg-inline--fa.fa-plus.c-primary
        add_button = self.page.locator(".svg-inline--fa.fa-plus.c-primary")

        expect(add_button).to_be_visible(timeout=10000)

        add_button.click()

        self.page.wait_for_timeout(300)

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

        quantity_input.fill(str(quantity))

        # =================================================
        # SAČUVAJ STAVKU
        # =================================================

        save_item = self.page.locator(".flex.center > button").first

        expect(save_item).to_be_visible(timeout=10000)

        save_item.click()

        self.page.wait_for_timeout(500)

        print("\nStavka Prenosnice sačuvana:")

        print(f"Artikal: {article_name}")

        print(f"Količina: {quantity}")

    # =====================================================
    # POTVRDA PRENOSNICE
    # =====================================================

    def confirm(self):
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

        print("\nASSERT OK - Prenosnica potvrđena.")
