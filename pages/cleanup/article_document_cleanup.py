import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class ArticleDocumentCleanup:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE ARTIKALA
    # =====================================================

    def _open_articles(self):
        self.navigation.open_codebook("Artikli")

        heading = self.page.get_by_role(
            "heading",
            name="Artikli",
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # FILTER ARTIKLA
    # =====================================================

    def _filter_article(self, article_name: str):
        filter_button = self.page.get_by_test_id("iui-icon-button").nth(2)

        expect(filter_button).to_be_visible(timeout=10000)

        expect(filter_button).to_be_enabled(timeout=10000)

        filter_button.click()

        self.page.wait_for_timeout(300)

        filter_input = self.page.get_by_test_id("iui-text-input").nth(3)

        try:
            expect(filter_input).to_be_visible(timeout=3000)

        except AssertionError:
            print("\nFilter Artikala se nije otvorio - " "pokušavam ponovo.")

            filter_button = self.page.get_by_test_id("iui-icon-button").nth(2)

            expect(filter_button).to_be_visible(timeout=5000)

            filter_button.click()

            self.page.wait_for_timeout(300)

            filter_input = self.page.get_by_test_id("iui-text-input").nth(3)

            expect(filter_input).to_be_visible(timeout=5000)

        filter_input.click()
        filter_input.fill(article_name)
        filter_input.press("Enter")

        self.page.wait_for_timeout(500)

    # =====================================================
    # OTVARANJE ARTIKLA
    # =====================================================

    def _open_article(self, article_name: str):
        article_cell = self.page.get_by_role(
            "cell",
            name=re.compile(
                re.escape(article_name),
                re.IGNORECASE,
            ),
        ).first

        expect(article_cell).to_be_visible(timeout=10000)

        print(f"\nOtvaram artikal: " f"{article_name}")

        article_cell.click()

        self.page.wait_for_timeout(500)

    # =====================================================
    # ROBNA KARTICA
    # =====================================================

    def _open_stock_history(self):
        stock_history_tab = self.page.get_by_test_id("iui-tab-stockHistory")

        expect(stock_history_tab).to_be_visible(timeout=10000)

        stock_history_tab.click()

        self.page.wait_for_timeout(500)

        print("\nRobna kartica otvorena.")

    # =====================================================
    # PRIPREMI ROBNU KARTICU ARTIKLA
    # =====================================================

    def _prepare_stock_history(
        self,
        article_name: str,
    ):
        self._open_articles()

        self._filter_article(article_name)

        article_rows = self.page.get_by_role("row").filter(
            has_text=re.compile(
                re.escape(article_name),
                re.IGNORECASE,
            )
        )

        expect(article_rows.first).to_be_visible(timeout=10000)

        self._open_article(article_name)

        self._open_stock_history()

    # =====================================================
    # REFRESH ROBNE KARTICE
    # =====================================================

    def _refresh_stock_history(
        self,
        article_name: str,
        deleted_document_number: str | None = None,
    ):
        self.page.bring_to_front()
        original_url = self.page.url

        try:
            # Selektor iz Codegen-a za Refresh Robne kartice.
            refresh_button = self.page.get_by_test_id("iui-icon-button").nth(5)

            expect(refresh_button).to_be_visible(timeout=5000)
            expect(refresh_button).to_be_enabled(timeout=5000)
            refresh_button.click(timeout=5000)

            # Nije poznat konkretan indikator zavrsetka ucitavanja.
            # Zadrzavamo kratko cekanje, uz proveru rezultata brisanja.
            self.page.wait_for_timeout(500)
            assert self.page.url == original_url, "Refresh je promenio stranicu."

            if deleted_document_number is not None:
                deleted_cells = self.page.get_by_role(
                    "cell", name=deleted_document_number, exact=True
                )
                expect(deleted_cells).to_have_count(0, timeout=5000)

            print("\nRobna kartica - Refresh izvršen.")

        except Exception as exc:
            print(
                "\nRefresh nije potvrđen - ponovo otvaram Robnu karticu."
                f"\nRazlog: {exc}"
            )
            self._prepare_stock_history(article_name)

        # Dodatna provera i nakon rezervnog otvaranja.
        if deleted_document_number is not None:
            expect(
                self.page.get_by_role("cell", name=deleted_document_number, exact=True)
            ).to_have_count(0, timeout=5000)

    # =====================================================
    # SVI POVEZANI DOKUMENTI
    # =====================================================

    def _get_related_document_numbers(self):
        """
        Čita sve brojeve dokumenata sa Robne kartice.

        Duplikati se uklanjaju jer isti dokument,
        npr. Izdatnica, može biti prikazan i kod
        Magacina i kod Nosioca troškova.
        """

        document_pattern = re.compile(
            r"[A-ZČĆŠĐŽ0-9]+-\d+/\d{4}",
            re.IGNORECASE,
        )

        cells = self.page.get_by_role("cell")

        cell_count = cells.count()

        print(f"\nUkupan broj ćelija " f"na Robnoj kartici: " f"{cell_count}")

        documents = []

        for index in range(cell_count):
            cell = cells.nth(index)

            try:
                cell_text = cell.inner_text().strip()
            except Exception:
                continue

            if not cell_text:
                continue

            normalized_text = " ".join(cell_text.split())

            match = document_pattern.search(normalized_text)

            if not match:
                continue

            document_number = match.group(0)

            if document_number not in documents:
                documents.append(document_number)

        if documents:
            print("\nPovezani dokumenti:")

            for document_number in documents:
                print(f" - {document_number}")

        else:
            print("\nNije pronađen nijedan " "povezani dokument.")

        return documents

    # =====================================================
    # PRONAĐI KONKRETAN DOKUMENT
    # =====================================================

    def _find_document_cell(
        self,
        document_number: str,
    ):
        document_cell = self.page.get_by_role(
            "cell",
            name=document_number,
            exact=True,
        )

        if document_cell.count() == 0:
            return None

        try:
            if not document_cell.first.is_visible():
                return None
        except Exception:
            return None

        return document_cell.first

    # =====================================================
    # OTVARANJE POVEZANOG DOKUMENTA
    # =====================================================

    def _open_related_document(
        self,
        document_cell,
    ):
        document_number = document_cell.inner_text().strip()

        print(f"\nOtvaram povezani dokument: " f"{document_number}")

        with self.page.expect_popup() as popup_info:
            document_cell.click()

        document_page = popup_info.value

        document_page.wait_for_load_state("domcontentloaded")

        print(f"\nOtvoren dokument: " f"{document_number}")

        return (
            document_page,
            document_number,
        )

    # =====================================================
    # VIDLJIV ERROR / INFO DIALOG
    # =====================================================

    def _get_visible_dialog(
        self,
        document_page: Page,
    ):
        dialogs = document_page.locator("[data-testid='iui-dialog']:visible")

        if dialogs.count() == 0:
            return None

        return dialogs.first

    # =====================================================
    # ZATVARANJE DIALOGA
    # =====================================================

    def _close_dialog(
        self,
        document_page: Page,
    ):
        dialog = self._get_visible_dialog(document_page)

        if dialog is None:
            return

        close_button = dialog.get_by_role(
            "button",
            name="Zatvori",
            exact=True,
        )

        if close_button.count() > 0 and close_button.first.is_visible():
            close_button.first.click()

        else:
            document_page.keyboard.press("Escape")

        document_page.wait_for_timeout(300)

    # =====================================================
    # OTKLJUČAVANJE
    # =====================================================

    def _unlock_document(
        self,
        document_page: Page,
        document_number: str,
    ):
        """
        Vraća:
            True  -> dokument je otključan
                     ili je već bio otključan

            False -> trenutno ga nije moguće
                     otključati
        """

        actions = document_page.get_by_role(
            "button",
            name="Akcije",
            exact=True,
        )

        expect(actions).to_be_visible(timeout=10000)

        actions.click()

        unlock_action = document_page.get_by_text(
            "Otključaj",
            exact=True,
        )

        try:
            expect(unlock_action).to_be_visible(timeout=3000)

        except AssertionError:
            # Ako Otključaj ne postoji,
            # dokument je najverovatnije već U izradi.
            print(f"\nDokument je već otključan: " f"{document_number}")

            document_page.keyboard.press("Escape")

            return True

        print(f"\nPokušavam otključavanje: " f"{document_number}")

        unlock_action.click()

        confirm_button = document_page.get_by_role(
            "button",
            name="Potvrdi",
            exact=True,
        )

        expect(confirm_button).to_be_visible(timeout=10000)

        confirm_button.click()

        # Dajemo backendu vreme da završi proveru.
        document_page.wait_for_timeout(1000)

        # Ako je ostao dialog posle potvrde,
        # otključavanje nije prošlo.
        dialog = self._get_visible_dialog(document_page)

        if dialog is not None:
            try:
                dialog_text = dialog.inner_text().strip()
            except Exception:
                dialog_text = ""

            print(
                f"\nNIJE moguće trenutno " f"otključati dokument: " f"{document_number}"
            )

            if dialog_text:
                print(f"Poruka: {dialog_text}")

            self._close_dialog(document_page)

            return False

        print(f"\nDokument otključan: " f"{document_number}")

        return True

    # =====================================================
    # BRISANJE DOKUMENTA
    # =====================================================

    def _delete_document(
        self,
        document_page: Page,
        document_number: str,
    ):
        actions = document_page.get_by_role(
            "button",
            name="Akcije",
            exact=True,
        )

        expect(actions).to_be_visible(timeout=10000)

        actions.click()

        delete_action = document_page.get_by_text(
            "Obriši",
            exact=True,
        )

        try:
            expect(delete_action).to_be_visible(timeout=5000)

        except AssertionError:
            print(f"\nOpcija Obriši nije dostupna za: " f"{document_number}")

            document_page.keyboard.press("Escape")

            return False

        print(f"\nBrišem dokument: " f"{document_number}")

        delete_action.click()

        confirmation_dialog = (
            document_page.get_by_test_id("iui-dialog")
            .filter(has_text="Potvrdite brisanje")
            .first
        )
        expect(confirmation_dialog).to_be_visible(timeout=10000)

        confirm_delete = confirmation_dialog.get_by_role(
            "button", name="Obriši", exact=True
        )
        expect(confirm_delete).to_be_visible(timeout=10000)
        confirm_delete.click()

        # Dijalog za potvrdu može ostati otvoren dok backend briše dokument.
        # Čekamo da potvrda nestane ili da se pojavi stvarna poruka o grešci,
        # i da nijedan loader više ne blokira stranicu.
        try:
            document_page.wait_for_function(
                """() => {
                    const visible = el => el.getClientRects().length > 0 &&
                        getComputedStyle(el).visibility !== 'hidden';
                    const loaders = [...document.querySelectorAll('[data-testid="iui-loader"]')];
                    if (loaders.some(visible)) return false;
                    const dialogs = [...document.querySelectorAll('[data-testid="iui-dialog"]')]
                        .filter(visible);
                    const pending = dialogs.some(el =>
                        el.innerText.includes('Potvrdite brisanje'));
                    const error = dialogs.some(el =>
                        el.innerText.includes('Došlo je do greške'));
                    return !pending || error;
                }""",
                timeout=30000,
            )
        except Exception as exc:
            # Ne zatvaramo dijalog niti računamo dokument kao obrisan
            # ako ishod zahteva nije poznat.
            print(f"\nBrisanje nije potvrđeno za {document_number}: {exc}")
            return False

        if document_page.is_closed():
            # Zatvaranje taba samo po sebi nije potvrda brisanja.
            return False

        dialog = self._get_visible_dialog(document_page)

        if dialog is not None:
            # Ako su prikazana dva dijaloga, čitamo stvarnu grešku.
            error_dialog = document_page.locator(
                "[data-testid='iui-dialog']:visible"
            ).filter(has_text="Došlo je do greške")
            if error_dialog.count() > 0:
                dialog = error_dialog.last
            print(
                f"\nNIJE moguće potvrditi brisanje: {document_number}"
                f"\nPoruka: {dialog.inner_text().strip()}"
            )
            # Popup se zatvara u finally bloku pozivaoca; ne klikćemo Zatvori
            # dok postoji mogućnost da je zahtev još u obradi.
            return False

        print(f"\nDokument obrisan: " f"{document_number}")

        return True

    # =====================================================
    # POKUŠAJ OTKLJUČAVANJA + BRISANJA
    # =====================================================

    def _try_unlock_and_delete_document(
        self,
        document_page: Page,
        document_number: str,
    ):
        unlocked = self._unlock_document(
            document_page=document_page,
            document_number=document_number,
        )

        if not unlocked:
            return False

        deleted = self._delete_document(
            document_page=document_page,
            document_number=document_number,
        )

        return deleted

    # =====================================================
    # CLEANUP DOKUMENATA ZA JEDAN ARTIKAL
    # =====================================================

    def delete_all_documents_for_article(
        self,
        article_name: str,
    ):
        deleted_documents = 0
        pass_number = 0

        print("\n========== CLEANUP DOKUMENATA " f"ZA {article_name} ==========")

        # Robnu karticu otvaramo samo jednom na početku.
        self._prepare_stock_history(article_name)
        confirmed_deleted = set()
        unresolved_documents = set()

        while True:
            pass_number += 1

            print("\n----------------------------------------")

            print(f"CLEANUP PROLAZ #{pass_number}")

            print("----------------------------------------")

            # =================================================
            # PROČITAJ TRENUTNO STANJE ROBNE KARTICE
            # =================================================

            document_numbers = self._get_related_document_numbers()

            # =================================================
            # NEMA VIŠE DOKUMENATA
            # =================================================

            if not document_numbers:
                # Završna nezavisna provera, da prazna tabela tokom
                # osvežavanja ne bi bila protumačena kao uspešan cleanup.
                self._prepare_stock_history(article_name)
                document_numbers = self._get_related_document_numbers()

                if not document_numbers:
                    if unresolved_documents:
                        raise AssertionError(
                            "Dokumenti više nisu na Robnoj kartici, ali njihovo "
                            "brisanje nije potvrđeno: "
                            + ", ".join(sorted(unresolved_documents))
                        )
                    print(f"\nArtikal {article_name} više nema povezanih dokumenata.")
                    break

            # Ako se već obrisani broj ponovo pojavi, ne brojimo ga dvaput.
            repeated = confirmed_deleted.intersection(document_numbers)
            if repeated:
                self._prepare_stock_history(article_name)
                document_numbers = self._get_related_document_numbers()
                repeated = confirmed_deleted.intersection(document_numbers)
                if repeated:
                    raise AssertionError(
                        "Na Robnoj kartici su i dalje dokumenti označeni kao obrisani: "
                        + ", ".join(sorted(repeated))
                    )
                if not document_numbers:
                    continue

            deleted_in_this_pass = 0
            blocked_documents = []

            # =================================================
            # PROBAJ SVAKI DOKUMENT IZ OVOG PROLAZA
            # =================================================

            for document_number in document_numbers:
                print("\n========================================")

                print(f"PROVERAVAM: {document_number}")

                print("========================================")

                # Tražimo novi locator na istoj, osveženoj Robnoj kartici.
                document_cell = self._find_document_cell(document_number)

                # Dokument je možda već nestao
                # kao posledica prethodne operacije.
                if document_cell is None:
                    print(
                        f"\nDokument više nije "
                        f"na Robnoj kartici: "
                        f"{document_number}"
                    )

                    continue

                (
                    document_page,
                    opened_document_number,
                ) = self._open_related_document(document_cell)

                try:
                    deleted = self._try_unlock_and_delete_document(
                        document_page=document_page,
                        document_number=(opened_document_number),
                    )

                except Exception as exc:
                    print(
                        f"\nCleanup nije uspeo za "
                        f"{opened_document_number}: "
                        f"{exc}"
                    )

                    deleted = False

                finally:
                    if not document_page.is_closed():
                        document_page.close()

                    self.page.bring_to_front()

                # Posle svakog pokušaja osvežavamo promet u glavnom tabu.
                # Ako je brisanje uspelo, očekujemo nestanak svih redova
                # sa tim brojem dokumenta (uključujući duplikate).
                self._refresh_stock_history(
                    article_name=article_name,
                    deleted_document_number=document_number if deleted else None,
                )

                if deleted:
                    confirmed_deleted.add(document_number)
                    unresolved_documents.discard(document_number)
                    deleted_documents += 1
                    deleted_in_this_pass += 1

                else:
                    unresolved_documents.add(document_number)
                    blocked_documents.append(document_number)

                    print(f"\nPreskačem za sada: " f"{document_number}")

            # =================================================
            # BAR JEDAN JE OBRISAN
            # =================================================

            if deleted_in_this_pass > 0:
                print(
                    f"\nU prolazu #{pass_number} "
                    f"obrisano dokumenata: "
                    f"{deleted_in_this_pass}"
                )

                if blocked_documents:
                    print("\nDokumenti koji će biti " "pokušani ponovo:")

                    for document_number in blocked_documents:
                        print(f" - {document_number}")

                # Počinje novi prolaz.
                # Dokument koji je bio blokiran možda
                # sada može da se otključa.
                continue

            # =================================================
            # NIŠTA NIJE OBRISANO
            # =================================================

            # Proveravamo još jednom da li dokumenti
            # zaista i dalje postoje.
            self._prepare_stock_history(article_name)

            remaining_documents = self._get_related_document_numbers()

            if not remaining_documents:
                if unresolved_documents:
                    raise AssertionError(
                        "Dokumenti više nisu na Robnoj kartici, ali njihovo "
                        "brisanje nije potvrđeno: "
                        + ", ".join(sorted(unresolved_documents))
                    )
                break

            raise AssertionError(
                "\nCleanup je zaustavljen jer "
                "nijedan preostali dokument nije "
                "moguće otključati/obrisati.\n"
                "Preostali dokumenti:\n - " + "\n - ".join(remaining_documents)
            )

        print("\n========================================")

        print(f"CLEANUP DOKUMENATA ZAVRŠEN " f"ZA {article_name}")

        print(f"Ukupno obrisano: " f"{deleted_documents}")

        print("========================================")

        return deleted_documents
