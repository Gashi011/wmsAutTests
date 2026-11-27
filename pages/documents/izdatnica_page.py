import re

from playwright.sync_api import Page, expect


class IzdatnicaPage:
    def __init__(self, page: Page):
        self.page = page

    # =====================================================
    # OTVARANJE IZDATNICA
    # =====================================================

    def open(self):
        outgoing_documents = self.page.locator("div").filter(
            has_text=re.compile(r"^Izlazna dokumenta$")
        )

        expect(outgoing_documents).to_be_visible(timeout=10000)

        outgoing_documents.click()

        izdatnica_link = self.page.get_by_role(
            "link",
            name="Izdatnica",
            exact=True,
        )

        expect(izdatnica_link).to_be_visible(timeout=10000)

        izdatnica_link.click()

    def _select_active_dropdown(
        self,
        index: int,
        option_text: str,
        exact: bool = False,
    ):
        dropdowns = self.page.locator(
            ".document-basic " "input[role='combobox']" ":not([disabled]):visible"
        )

        count = dropdowns.count()

        print(f"\nTrenutno aktivnih dropdown-a: {count}")

        dropdown = dropdowns.nth(index)

        expect(dropdown).to_be_visible(timeout=10000)

        dropdown_id = dropdown.get_attribute("id")

        print(f"Koristim dropdown index {index}: " f"{dropdown_id}")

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

        expect(option).to_be_visible(timeout=10000)

        option.click()

        self.page.wait_for_timeout(300)

    def create_draft(
        self,
        warehouse_name: str,
        employee_name: str,
        cost_holder_code: str,
    ):
        self.open()

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True,
        )

        expect(create_button).to_be_visible(timeout=10000)

        create_button.click()

        heading = self.page.get_by_role(
            "heading",
            name="Dokument / Dodaj dokument - Izdatnica",
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

        print("\nForma za kreiranje Izdatnice otvorena.")

        # =================================================
        # 1. NOSILAC ZALIHA / MAGACIN
        #
        # Početno aktivni dropdown-i:
        # 0 = Nosilac zaliha
        # 1 = Tip ciljnog nosioca
        # =================================================

        self._select_active_dropdown(
            index=0,
            option_text=warehouse_name,
        )

        print(f"\nIzabran magacin: " f"{warehouse_name}")

        # =================================================
        # 2. TIP CILJNOG NOSIOCA
        # =================================================

        self._select_active_dropdown(
            index=1,
            option_text="Nosilac troškova",
            exact=True,
        )

        print("\nTip ciljnog nosioca: " "Nosilac troškova")

        # =================================================
        # 3. CILJNI NOSILAC
        #
        # Nakon izbora tipa aktivira se novo polje.
        # Sada je:
        # 0 = Nosilac zaliha
        # 1 = Tip ciljnog nosioca
        # 2 = Ciljni nosilac
        # 3 = Magacioner
        # =================================================

        self._select_active_dropdown(
            index=2,
            option_text=cost_holder_code,
        )

        print(f"\nIzabran nosilac troškova: " f"{cost_holder_code}")

        # =================================================
        # 4. MAGACIONER
        # =================================================

        self._select_active_dropdown(
            index=3,
            option_text=employee_name,
        )

        print(f"\nIzabran magacioner: " f"{employee_name}")

        # =================================================
        # SAČUVAJ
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

        print("\nDraft Izdatnica kreirana.")

        print(f"URL Izdatnice: " f"{document_url}")

        return document_url

    # =====================================================
    # KREIRANJE DRAFT IZDATNICE
    # =====================================================

    def _select_dropdown(
        self,
        index: int,
        option_name: str,
        exact: bool = False,
    ):
        dropdowns = self.page.locator("input[id^='react-select-'][id$='-input']")

        dropdown = dropdowns.nth(index)

        expect(dropdown).to_be_visible(timeout=10000)

        dropdown_id = dropdown.get_attribute("id")

        print(f"\nDropdown index {index}: " f"{dropdown_id}")

        self.page.keyboard.press("Escape")

        dropdown.click()

        if exact:
            option = self.page.get_by_role(
                "option",
                name=option_name,
                exact=True,
            )
        else:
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
    # STAVKE
    # =====================================================

    def _open_items(self):
        items_tab = self.page.get_by_test_id("iui-tab-items")

        expect(items_tab).to_be_visible(timeout=10000)

        items_tab.click()

        self.page.wait_for_timeout(300)

    def _open_add_item(self):
        add_item = self.page.get_by_role(
            "cell",
            name="Dodaj stavku",
            exact=True,
        )

        expect(add_item).to_be_visible(timeout=10000)

        add_item.click()

    def _select_article(
        self,
        article_name: str,
    ):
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

    def _fill_quantity(
        self,
        quantity: str,
    ):
        quantity_input = self.page.get_by_role(
            "textbox",
            name="Količina",
            exact=True,
        )

        expect(quantity_input).to_be_visible(timeout=10000)

        quantity_input.click()
        quantity_input.fill(quantity)

    def _save_item(self):
        save_item = self.page.locator(".flex.center > button").first

        expect(save_item).to_be_visible(timeout=10000)

        save_item.click()

    # =====================================================
    # GREŠKA
    # =====================================================

    def _read_and_close_error(self):
        dialog = self.page.locator(".iui-dialog-container:visible").last

        expect(dialog).to_be_visible(timeout=10000)

        error_text = dialog.inner_text().strip()

        print("\nOčekivana greška:")

        print(error_text)

        close_button = dialog.locator(".iui-btn.iui-icon-btn.simple.neutral").first

        if close_button.count() > 0:
            close_button.click()
        else:
            dialog.locator(".iui-dialog-header button").first.click()

        self.page.wait_for_timeout(300)

        return error_text

    # =====================================================
    # PRVI POKUŠAJ - NEMA POČETNOG STANJA
    # =====================================================

    def attempt_without_stock(
        self,
        article_name: str,
        quantity: str = "5000",
    ):
        print("\n========== IZDATNICA BEZ ZALIHE ==========")

        self._open_items()

        self._open_add_item()

        self._select_article(article_name)

        self._fill_quantity(quantity)

        self._save_item()

        error_text = self._read_and_close_error()

        assert error_text, "Očekivana je greška jer artikal " "nema raspoloživu zalihu."

        print("\nASSERT OK - nije moguće dodati " "stavku bez zalihe.")

        # Nakon greške modal za dodavanje stavke
        # može ostati otvoren.
        visible_dialogs = self.page.locator(".iui-dialog-container:visible")

        if visible_dialogs.count() > 0:
            item_dialog = visible_dialogs.last

            close_button = item_dialog.locator(
                ".iui-btn.iui-icon-btn.simple.neutral"
            ).first

            if close_button.count() > 0:
                close_button.click()

                self.page.wait_for_timeout(300)

        return error_text

    # =====================================================
    # OTVORI ISTU IZDATNICU
    # =====================================================

    def open_existing(
        self,
        document_url: str,
    ):
        print("\nVraćam se na prethodno kreiranu " "Izdatnicu.")

        self.page.goto(document_url)

        self.page.wait_for_load_state("domcontentloaded")

        self.page.wait_for_timeout(500)

    # =====================================================
    # PREVELIKA KOLIČINA -> DOBRA KOLIČINA
    # =====================================================

    def add_item_after_stock(
        self,
        article_name: str,
        excessive_quantity: str,
        valid_quantity: str,
    ):
        print("\n========== TEST PREVELIKE KOLIČINE ==========")

        self._open_items()

        self._open_add_item()

        self._select_article(article_name)

        # =================================================
        # PREVELIKA KOLIČINA
        # =================================================

        self._fill_quantity(excessive_quantity)

        print(f"\nPokušavam količinu veću od zalihe: " f"{excessive_quantity}")

        self._save_item()

        error_text = self._read_and_close_error()

        assert error_text, "Očekivana je greška zbog " "nedovoljne zalihe."

        print("\nASSERT OK - prevelika količina " "nije dozvoljena.")

        # =================================================
        # ISPRAVNA KOLIČINA
        # =================================================

        print(f"\nMenjam količinu na dozvoljenu: " f"{valid_quantity}")

        self._fill_quantity(valid_quantity)

        self._save_item()

        self.page.wait_for_timeout(700)

        print("\nStavka uspešno sačuvana sa " "dozvoljenom količinom.")

    # =====================================================
    # POTVRDA IZDATNICE
    # =====================================================

    def confirm_document(self):
        # =====================================================
        # SAČUVAJ DOKUMENT PRE POTVRDE
        # =====================================================

        save_button = self.page.get_by_role(
            "button",
            name="Sačuvaj",
            exact=True,
        )

        expect(save_button).to_be_visible(timeout=10000)

        save_button.click()

        self.page.wait_for_timeout(700)

        print("\nDokument sačuvan pre potvrđivanja.")

        # =====================================================
        # AKCIJE
        # =====================================================

        actions = self.page.get_by_role(
            "button",
            name="Akcije",
            exact=True,
        )

        expect(actions).to_be_visible(timeout=10000)

        actions.click()

        # =====================================================
        # POTVRDI
        # =====================================================

        confirm_action = self.page.get_by_text(
            "Potvrdi",
            exact=True,
        )

        expect(confirm_action).to_be_visible(timeout=10000)

        confirm_action.click()

        # =====================================================
        # FINALNA POTVRDA
        # =====================================================

        confirm_button = self.page.get_by_role(
            "button",
            name="Potvrdi",
            exact=True,
        )

        expect(confirm_button).to_be_visible(timeout=10000)

        confirm_button.click()

        self.page.wait_for_timeout(700)

        print("\nASSERT OK - Izdatnica potvrđena.")
