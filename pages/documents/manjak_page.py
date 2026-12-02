import re

from playwright.sync_api import Page, expect


class ManjakPage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        link = self.page.get_by_role("link", name="Manjak", exact=True)
        if not link.is_visible():
            section = self.page.get_by_text("Izlazna dokumenta", exact=True)
            expect(section).to_be_visible(timeout=10000)
            section.click()
        expect(link).to_be_visible(timeout=10000)
        link.click()

    def _select_active_dropdown(self, index: int, option_text: str, exact=False):
        dropdown = self.page.locator(
            "input[role='combobox']:not([disabled]):visible"
        ).nth(index)
        expect(dropdown).to_be_visible(timeout=10000)
        dropdown.click()
        option = self.page.get_by_role(
            "option",
            name=option_text if exact else re.compile(re.escape(option_text), re.IGNORECASE),
            exact=exact,
        )
        expect(option).to_have_count(1, timeout=10000)
        expect(option).to_be_visible(timeout=10000)
        option.click()
        print(f"Izabrana opcija: {option_text}")

    def create_draft(self, holder_type: str, holder_name: str,
                     employee_name: str, note: str = "AUT Manjak"):
        assert holder_type in {"Magacin", "Mesto troška", "Nosilac troškova"}
        self.open()
        create = self.page.get_by_role("button", name="Kreiraj", exact=True)
        fallback = self.page.get_by_test_id("iui-button")
        # Codegen: na listi Manjka postoji iui-button za kreiranje.
        expect(create.or_(fallback).first).to_be_visible(timeout=10000)
        if create.is_visible():
            create.click()
        else:
            expect(fallback).to_have_count(1, timeout=10000)
            fallback.click()

        self._select_active_dropdown(0, holder_type, exact=True)
        self._select_active_dropdown(1, holder_name)
        if holder_type == "Magacin":
            self._select_active_dropdown(2, employee_name)
        else:
            print(f"INFO - Magacioner nije potreban za {holder_type}.")

        note_input = self.page.locator(
            '[data-testid="iui-text-input"]:not([disabled]):visible'
        ).last
        expect(note_input).to_be_editable(timeout=10000)
        note_input.fill(note)
        expect(note_input).to_have_value(note)

        save = self.page.get_by_role("button", name="Sačuvaj", exact=True)
        expect(save).to_be_visible(timeout=10000)
        save.click()
        expect(self.page.get_by_test_id("iui-tab-items")).to_be_visible(timeout=10000)
        print(f"\nManjak kreiran: {holder_type} / {holder_name}\nURL: {self.page.url}")

    def _close_actions_menu(self):
        backdrop = self.page.locator(
            '[data-testid="iui-menu-backdrop"][aria-expanded="true"]:visible'
        )
        if backdrop.count() == 0:
            return

        self.page.keyboard.press("Escape")
        try:
            expect(backdrop).to_have_count(0, timeout=1000)
        except AssertionError:
            # Klik izvan menija, na backdrop, umesto na blokirano dugme Akcije.
            backdrop.last.click(position={"x": 5, "y": 5}, timeout=5000)
            expect(backdrop).to_have_count(0, timeout=5000)

    def _request_confirmation(self):
        actions = self.page.get_by_role("button", name="Akcije", exact=True)
        expect(actions).to_be_visible(timeout=10000)
        action = self.page.get_by_text("Potvrdi", exact=True)
        if not action.is_visible():
            actions.click()
        expect(action).to_be_visible(timeout=10000)
        action.click()
        button = self.page.get_by_role("button", name="Potvrdi", exact=True)
        expect(button).to_be_visible(timeout=10000)
        button.click()

    def assert_cannot_confirm_without_items(self):
        self._request_confirmation()

        # Ne prihvatamo sam prikaz dijaloga za potvrdu kao negativan rezultat.
        # Sačekaj poruku o grešci (isti naslov kao u dosadašnjim ERP testovima).
        dialog = self.page.locator(".iui-dialog-container:visible").filter(
            has_text=re.compile(r"Došlo je do greške|Greška|Upozorenje", re.IGNORECASE)
        ).last
        expect(dialog).to_be_visible(timeout=10000)
        expect(dialog).to_contain_text(
            "Nije moguće potvrditi dokument bez stavki.", timeout=10000
        )
        print(f"\nOčekivana greška pri potvrdi bez stavki:\n{dialog.inner_text()}")
        close = dialog.get_by_test_id("iui-dialog-title").get_by_test_id("iui-icon-button")
        expect(close).to_be_visible(timeout=10000)
        close.click()
        expect(dialog).to_be_hidden(timeout=10000)

        # Dokument mora ostati u izradi: Potvrdi je i dalje dostupno.
        actions = self.page.get_by_role("button", name="Akcije", exact=True)
        action = self.page.get_by_text("Potvrdi", exact=True)
        if not action.is_visible():
            self._close_actions_menu()
            actions.click()
        expect(action).to_be_visible(timeout=10000)
        self._close_actions_menu()
        print("\nASSERT OK - Manjak nije potvrđen bez stavki.")

    def add_item(self, article_name: str, quantity: int):
        assert quantity > 0
        tab = self.page.get_by_test_id("iui-tab-items")
        expect(tab).to_be_visible(timeout=10000)
        tab.click()
        add = self.page.get_by_role("table").get_by_text("Dodaj stavku", exact=True)
        expect(add).to_be_visible(timeout=10000)
        add.click()

        dropdown = self.page.locator(".css-1lx7dxn").first
        expect(dropdown).to_be_visible(timeout=10000)
        dropdown.click()
        option = self.page.get_by_role(
            "option", name=re.compile(re.escape(article_name), re.IGNORECASE)
        )
        expect(option).to_have_count(1, timeout=10000)
        option.click()

        quantity_input = self.page.get_by_role("textbox", name="Količina", exact=True)
        expect(quantity_input).to_be_editable(timeout=10000)
        quantity_input.fill(str(quantity))
        actual = quantity_input.input_value().replace(".", "").replace(" ", "")
        assert actual == str(quantity), f"Očekivana količina {quantity}, uneta {actual}"
        save = self.page.locator(".flex.center > button").first
        expect(save).to_be_visible(timeout=10000)
        save.click()
        expect(self.page.get_by_role("table").get_by_text(
            re.compile(re.escape(article_name), re.IGNORECASE)
        ).first).to_be_visible(timeout=10000)
        print(f"\nStavka Manjka: {article_name}, količina: {quantity}")

    def confirm(self):
        self._request_confirmation()
        # Sačekaj da dijalog nestane, a zatim proveri dostupnost Otključaj.
        expect(self.page.locator(".iui-dialog-container:visible")).to_have_count(0, timeout=10000)
        actions = self.page.get_by_role("button", name="Akcije", exact=True)
        unlock = self.page.get_by_text("Otključaj", exact=True)
        if not unlock.is_visible():
            self._close_actions_menu()
            actions.click()
        expect(unlock).to_be_visible(timeout=10000)
        self._close_actions_menu()
        print("\nASSERT OK - Manjak potvrđen.")
