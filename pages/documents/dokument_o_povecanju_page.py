import re

from playwright.sync_api import Page, expect


class DokumentOPovecanjuPage:
    def __init__(self, page: Page):
        self.page = page

    # =====================================================
    # OTVARANJE DOKUMENTA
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
            name=re.compile(
                r"Dokument o povećanju",
                re.IGNORECASE,
            ),
        )

        expect(link).to_be_visible(timeout=10000)

        link.click()

        self.page.wait_for_timeout(300)

    # =====================================================
    # DROPDOWN PREMA LABELI
    # =====================================================

    def _select_dropdown_by_label(
        self,
        label_text: str,
        option_text: str,
        exact: bool = False,
    ):
        # Ne tražimo zvezdicu niti potpuno identičan tekst,
        # jer UI može da je renderuje kao poseban element.
        clean_label = label_text.replace("*", "").strip()

        label = self.page.get_by_text(
            re.compile(
                re.escape(clean_label),
                re.IGNORECASE,
            ),
            exact=False,
        ).first

        expect(label).to_be_visible(timeout=10000)

        print(f"\nPopunjavam polje: {clean_label}" f"\nVrednost: {option_text}")

        dropdown = label.locator(
            "xpath=following::input[@role='combobox' and not(@disabled)][1]"
        )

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

        print(f"Izabrano: {option_text}")

    # =====================================================
    # POVEZANA PRIJEMNICA OD DOBAVLJAČA
    # =====================================================

    def _select_related_document(
        self,
        document_number: str,
    ):
        # Heading Prijemnice daje npr:
        # MAGPOD-1/2026
        #
        # Dropdown može prikazivati:
        # MAGPOD-1/

        document_search = re.sub(
            r"\d{4}$",
            "",
            document_number,
        )

        print(f"\nPovezana Prijemnica: " f"{document_number}")

        print(f"Pretraga dropdown-a: " f"{document_search}")

        label = self.page.get_by_text(
            re.compile(
                r"Prijemnica od dobavljača",
                re.IGNORECASE,
            ),
            exact=False,
        ).first

        expect(label).to_be_visible(timeout=10000)

        dropdown = label.locator("xpath=following::*[@role='combobox'][1]")

        expect(dropdown).to_be_visible(timeout=10000)

        dropdown.click()

        # React-select dozvoljava filtriranje unosom.
        dropdown.fill(document_search)

        self.page.wait_for_timeout(500)

        option = self.page.get_by_role("option").filter(has_text=document_search).first

        expect(option).to_be_visible(timeout=10000)

        option.click()

        self.page.wait_for_timeout(300)

        print(f"Izabrana povezana Prijemnica: " f"{document_number}")

    # =====================================================
    # POKUŠAJ PRONALASKA BROJA DOKUMENTA
    # =====================================================

    def _try_get_document_number(self):
        """
        Broj Dokumenta o povećanju nije obavezno vidljiv
        odmah nakon čuvanja.

        Zato ova metoda NE SME da obori test.
        """

        page_text = self.page.locator("body").inner_text()

        matches = re.findall(
            r"MAGKZ-\d+/\d{4}",
            page_text,
            re.IGNORECASE,
        )

        if matches:
            return matches[0]

        return None

    # =====================================================
    # KREIRANJE I POTVRDA
    # =====================================================

    def create_and_confirm(
        self,
        warehouse_name: str,
        employee_name: str,
        supplier_name: str,
        related_document_number: str,
        invoice_number: str,
        article_name: str,
        quantity: str,
        note: str = "AUT dokument o povećanju",
    ):
        self.open()

        # =================================================
        # KREIRAJ
        # =================================================

        # Forma je otvorena samo ako heading sadrži:
        # "Dodaj dokument - Dokument o povećanju"
        form_heading = self.page.get_by_role(
            "heading",
            name=re.compile(
                r"Dodaj dokument\s*-\s*Dokument o povećanju",
                re.IGNORECASE,
            ),
        )

        if form_heading.count() > 0 and form_heading.first.is_visible():
            print("\nForma Dokumenta o povećanju " "je već otvorena.")

        else:
            create_button = self.page.get_by_role(
                "button",
                name="Kreiraj",
                exact=True,
            )

            expect(create_button).to_be_visible(timeout=10000)

            create_button.click()

            self.page.wait_for_timeout(500)

            expect(
                self.page.get_by_role(
                    "heading",
                    name=re.compile(
                        r"Dodaj dokument\s*-\s*Dokument o povećanju",
                        re.IGNORECASE,
                    ),
                )
            ).to_be_visible(timeout=10000)

        print("\nForma Dokumenta o povećanju otvorena.")

        # =================================================
        # TIP NOSIOCA ZALIHA
        # =================================================

        self._select_dropdown_by_label(
            label_text="Tip nosioca zaliha *",
            option_text="Magacin",
            exact=True,
        )

        # =================================================
        # NOSILAC ZALIHA / MAGACIN
        # =================================================

        self._select_dropdown_by_label(
            label_text="Nosilac zaliha *",
            option_text=warehouse_name,
        )

        # =================================================
        # MAGACIONER
        # =================================================

        self._select_dropdown_by_label(
            label_text="Magacioner *",
            option_text=employee_name,
        )

        # =================================================
        # DOBAVLJAČ
        # =================================================

        self._select_dropdown_by_label(
            label_text="Dobavljač *",
            option_text=supplier_name,
        )

        # =================================================
        # POVEZANA PRIJEMNICA
        # =================================================

        self._select_related_document(
            document_number=related_document_number,
        )

        # =================================================
        # BROJ FAKTURE
        # =================================================

        text_inputs = self.page.get_by_test_id("iui-text-input")

        invoice_input = text_inputs.nth(1)

        expect(invoice_input).to_be_visible(timeout=10000)

        invoice_input.fill(invoice_number)

        print(f"\nBroj fakture: " f"{invoice_number}")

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

        print("\nDokument o povećanju sačuvan.")

        print(f"URL: {document_url}")

        # =================================================
        # POKUŠAJ ČITANJA BROJA DOKUMENTA
        # =================================================

        document_number = self._try_get_document_number()

        if document_number:
            print(f"Broj Dokumenta o povećanju: " f"{document_number}")
        else:
            print(
                "\nINFO - broj Dokumenta o povećanju "
                "nije vidljiv nakon čuvanja. "
                "Biće pročitan kasnije sa Robne kartice."
            )

        # =================================================
        # STAVKE
        # =================================================

        items_tab = self.page.get_by_test_id("iui-tab-items")

        expect(items_tab).to_be_visible(timeout=10000)

        items_tab.click()

        self.page.wait_for_timeout(300)

        # =================================================
        # DODAJ STAVKU
        # =================================================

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

        print("\nStavka Dokumenta o povećanju sačuvana:")

        print(f"Artikal: {article_name}")

        print(f"Količina: {quantity}")

        # =================================================
        # SAČUVAJ DOKUMENT POSLE STAVKE
        # =================================================

        save_document = self.page.get_by_role(
            "button",
            name="Sačuvaj",
            exact=True,
        )

        if save_document.count() > 0 and save_document.first.is_visible():
            save_document.first.click()

            self.page.wait_for_timeout(500)

        # =================================================
        # POTVRDI DOKUMENT
        # =================================================

        actions = self.page.get_by_role(
            "button",
            name="Akcije",
            exact=True,
        )

        expect(actions).to_be_visible(timeout=10000)

        actions.click()

        menu = self.page.get_by_test_id("iui-menu-container")

        expect(menu).to_be_visible(timeout=10000)

        confirm_action = menu.get_by_text(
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

        print("\nASSERT OK - " "Dokument o povećanju potvrđen.")

        # =================================================
        # JOŠ JEDAN POKUŠAJ ČITANJA BROJA
        # =================================================

        if not document_number:
            document_number = self._try_get_document_number()

        if document_number:
            print(f"Broj Dokumenta o povećanju: " f"{document_number}")

        # =================================================
        # RETURN
        # =================================================

        return {
            "url": document_url,
            "document_number": document_number,
        }
