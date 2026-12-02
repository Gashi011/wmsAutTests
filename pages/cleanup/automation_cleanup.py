import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation
from pages.cleanup.article_document_cleanup import ArticleDocumentCleanup

# =====================================================
# CLEANUP IZUZECI
# =====================================================

WAREHOUSE_CLEANUP_EXCEPTIONS = {
    "AUT-MAG-1796048147",
    "AUT-MAG-1796134410",
    "AUT-MAG-1796135362",
}

ARTICLE_CLEANUP_EXCEPTIONS = {
    "AUT-ART-1796048147",
    "AUT-ART-1795680780",
    "AUT-ART-1796134410",
}


# AKO ŽELIMO DA BUDE PRAZNO KORISTIMO:
#
# WAREHOUSE_CLEANUP_EXCEPTIONS = set()
# ARTICLE_CLEANUP_EXCEPTIONS = set()
#
#
# KADA PRAVIMO IZUZETAK:
#
# WAREHOUSE_CLEANUP_EXCEPTIONS = {
#     "AUT-MAG-1795598922",
# }
#
# ARTICLE_CLEANUP_EXCEPTIONS = {
#     "AUT-ART-1795687996",
# }


class AutomationCleanup:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)
        self.article_document_cleanup = ArticleDocumentCleanup(page)

    # =====================================================
    # IZUZETAK HELPERI
    # =====================================================

    def _is_warehouse_cleanup_exception(
        self,
        warehouse_name: str,
    ):
        return warehouse_name in WAREHOUSE_CLEANUP_EXCEPTIONS

    def _is_article_cleanup_exception(
        self,
        article_name: str,
    ):
        return article_name in ARTICLE_CLEANUP_EXCEPTIONS

    # =====================================================
    # OPŠTI HELPERI
    # =====================================================

    def _open_codebook_list(self, name: str):
        self.navigation.open_codebook(name)

        heading = self.page.get_by_role(
            "heading",
            name=name,
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # FILTERI
    # =====================================================

    def _open_filters(
        self,
        button_index: int,
    ):
        filter_button = self.page.get_by_test_id("iui-icon-button").nth(button_index)

        expect(filter_button).to_be_visible(timeout=10000)

        expect(filter_button).to_be_enabled(timeout=10000)

        filter_button.click()

        self.page.wait_for_timeout(300)

        filter_input = self.page.get_by_test_id("iui-text-input").nth(3)

        try:
            expect(filter_input).to_be_visible(timeout=3000)

        except AssertionError:
            print("\nFilteri se nisu otvorili - " "pokušavam ponovo.")

            filter_button = self.page.get_by_test_id("iui-icon-button").nth(
                button_index
            )

            expect(filter_button).to_be_enabled(timeout=5000)

            filter_button.click()

            self.page.wait_for_timeout(300)

            filter_input = self.page.get_by_test_id("iui-text-input").nth(3)

            expect(filter_input).to_be_visible(timeout=5000)

        return filter_input

    def _filter_with_enter(
        self,
        value: str,
        button_index: int,
    ):
        filter_input = self._open_filters(button_index=button_index)

        filter_input.click()
        filter_input.fill(value)
        filter_input.press("Enter")

        self.page.wait_for_timeout(500)

    # =====================================================
    # OPŠTA POTVRDA BRISANJA
    # =====================================================

    def _confirm_delete(self):
        confirm = self.page.get_by_role(
            "button",
            name="Obriši",
            exact=True,
        )

        expect(confirm).to_be_visible(timeout=10000)

        confirm.click()

        self.page.wait_for_timeout(500)

    # =====================================================
    # ARTIKLI - HELPERI
    # =====================================================

    def _get_automation_article_rows(self):
        return self.page.get_by_role("row").filter(
            has_text=re.compile(
                r"AUT-ART-\d+",
                re.IGNORECASE,
            )
        )

    def _get_article_name_from_row(
        self,
        row,
    ):
        row_text = row.inner_text()

        match = re.search(
            r"AUT-ART-\d+",
            row_text,
            re.IGNORECASE,
        )

        if not match:
            raise AssertionError(
                "Nije pronađen AUT naziv artikla " f"u redu:\n{row_text}"
            )

        return match.group(0)

    # =====================================================
    # GREŠKA - ARTIKAL JE KORIŠĆEN
    # =====================================================

    def _close_article_used_error(self):
        error_text = "Artikal je korišćen u dokumentima " "i ne može biti obrisan."

        error_dialog = (
            self.page.locator(".iui-dialog-container").filter(has_text=error_text).last
        )

        expect(error_dialog).to_be_visible(timeout=10000)

        print("\nZatvaram poruku da je artikal " "korišćen u dokumentima.")

        error_close = error_dialog.locator(".iui-dialog-header button").first

        expect(error_close).to_be_visible(timeout=10000)

        error_close.click()

        expect(error_dialog).to_be_hidden(timeout=5000)

        self.page.wait_for_timeout(300)

        visible_dialogs = self.page.locator(".iui-dialog-container:visible")

        if visible_dialogs.count() > 0:
            delete_dialog = visible_dialogs.last

            close_button = delete_dialog.locator(".iui-dialog-header button").first

            expect(close_button).to_be_visible(timeout=5000)

            close_button.click()

            self.page.wait_for_timeout(300)

    # =====================================================
    # POKUŠAJ BRISANJA ARTIKLA
    # =====================================================

    def _try_delete_article(
        self,
        article_row,
        article_name: str,
    ):
        print(f"\nPokušavam brisanje artikla: " f"{article_name}")

        delete_button = article_row.locator(".iui-btn.iui-icon-btn.simple.danger").first

        expect(delete_button).to_be_visible(timeout=10000)

        delete_button.click()

        confirm = self.page.get_by_role(
            "button",
            name="Obriši",
            exact=True,
        )

        expect(confirm).to_be_visible(timeout=10000)

        confirm.click()

        error_message = self.page.get_by_text(
            ("Artikal je korišćen u dokumentima " "i ne može biti obrisan."),
            exact=False,
        )

        try:
            expect(error_message).to_be_visible(timeout=3000)

        except AssertionError:
            print(f"\nArtikal uspešno obrisan: " f"{article_name}")

            self.page.wait_for_timeout(500)

            return True

        print(f"\nArtikal {article_name} je korišćen " "u dokumentima.")

        self._close_article_used_error()

        return False

    # =====================================================
    # CLEANUP ARTIKALA
    # =====================================================

    def delete_all_test_articles(self):
        deleted_articles = 0

        while True:
            self._open_codebook_list("Artikli")

            self._filter_with_enter(
                value="AUT-ART-",
                button_index=2,
            )

            automation_articles = self._get_automation_article_rows()

            count = automation_articles.count()

            print(f"\nPronađeno AUT artikala: " f"{count}")

            if count == 0:
                break

            # =================================================
            # TRAŽIMO PRVI ARTIKAL KOJI NIJE IZUZETAK
            # =================================================

            article_row = None
            article_name = None

            for index in range(count):
                current_row = automation_articles.nth(index)

                current_name = self._get_article_name_from_row(current_row)

                # =============================================
                # CLEANUP IZUZETAK
                # =============================================

                if self._is_article_cleanup_exception(current_name):
                    print(
                        f"\nPRESKAČEM artikal zbog "
                        f"cleanup izuzetka: "
                        f"{current_name}"
                    )

                    continue

                # =============================================
                # NAŠLI SMO ARTIKAL ZA BRISANJE
                # =============================================

                article_row = current_row
                article_name = current_name

                break

            # =================================================
            # OSTALI SU SAMO IZUZECI
            # =================================================

            if article_row is None:
                print("\nNema više AUT artikala " "za brisanje.")

                if ARTICLE_CLEANUP_EXCEPTIONS:
                    print("Preostali AUT artikli su " "cleanup izuzeci:")

                    for exception in sorted(ARTICLE_CLEANUP_EXCEPTIONS):
                        print(f" - {exception}")

                break

            # =================================================
            # POKUŠAJ BRISANJA ARTIKLA
            # =================================================

            deleted = self._try_delete_article(
                article_row=article_row,
                article_name=article_name,
            )

            if deleted:
                deleted_articles += 1
                continue

            # =================================================
            # ARTIKAL JE U DOKUMENTIMA
            # =================================================

            self.article_document_cleanup.delete_all_documents_for_article(article_name)

        print(f"\nObrisano artikala: " f"{deleted_articles}")

        return deleted_articles

    # =====================================================
    # CLEANUP MAGACINA
    # =====================================================

    def delete_all_test_warehouses(self):
        deleted = 0

        while True:
            self._open_codebook_list("Magacini")

            self._filter_with_enter(
                value="AUT-MAG",
                button_index=2,
            )

            automation_warehouses = self.page.get_by_role("row").filter(
                has_text=re.compile(
                    r"AUT-MAG-\d+",
                    re.IGNORECASE,
                )
            )

            count = automation_warehouses.count()

            print(f"\nPronađeno AUT magacina: " f"{count}")

            if count == 0:
                break

            # =================================================
            # TRAŽIMO PRVI MAGACIN KOJI NIJE IZUZETAK
            # =================================================

            warehouse_row = None
            warehouse_name = None

            for index in range(count):
                current_row = automation_warehouses.nth(index)

                row_text = current_row.inner_text()

                match = re.search(
                    r"AUT-MAG-\d+",
                    row_text,
                    re.IGNORECASE,
                )

                if not match:
                    continue

                current_name = match.group(0)

                # =============================================
                # CLEANUP IZUZETAK
                # =============================================

                if self._is_warehouse_cleanup_exception(current_name):
                    print(
                        f"\nPRESKAČEM magacin zbog "
                        f"cleanup izuzetka: "
                        f"{current_name}"
                    )

                    continue

                # =============================================
                # NAŠLI SMO MAGACIN ZA BRISANJE
                # =============================================

                warehouse_row = current_row
                warehouse_name = current_name

                break

            # =================================================
            # OSTALI SU SAMO IZUZECI
            # =================================================

            if warehouse_row is None:
                print("\nNema više AUT magacina " "za brisanje.")

                if WAREHOUSE_CLEANUP_EXCEPTIONS:
                    print("Preostali AUT magacini su " "cleanup izuzeci:")

                    for exception in sorted(WAREHOUSE_CLEANUP_EXCEPTIONS):
                        print(f" - {exception}")

                break

            # =================================================
            # BRISANJE ODABRANOG MAGACINA
            # =================================================

            print(f"\nBrišem magacin: " f"{warehouse_name}")

            warehouse_cell = warehouse_row.get_by_text(
                warehouse_name,
                exact=True,
            )

            expect(warehouse_cell).to_be_visible(timeout=10000)

            warehouse_cell.click()

            self.page.wait_for_timeout(300)

            # =================================================
            # AKCIJE
            # =================================================

            actions = self.page.get_by_role(
                "button",
                name="Akcije",
            )

            expect(actions).to_be_visible(timeout=10000)

            actions.click()

            delete_action = self.page.get_by_text("Brisanje magacina")

            try:
                expect(delete_action).to_be_visible(timeout=3000)

            except AssertionError:
                print("\nMeni Akcije se nije otvorio - " "pokušavam ponovo.")

                actions.click()

                expect(delete_action).to_be_visible(timeout=5000)

            delete_action.click()

            self._confirm_delete()

            deleted += 1

        print(f"\nObrisano magacina: " f"{deleted}")

        return deleted

    # =====================================================
    # CLEANUP ZAPOSLENIH
    # =====================================================

    def delete_all_test_employees(self):
        deleted = 0

        while True:
            self._open_codebook_list("Zaposleni")

            self._filter_with_enter(
                value="AUT-ZAP",
                button_index=1,
            )

            automation_employees = self.page.get_by_role("row").filter(
                has_text=re.compile(
                    r"AUT-ZAP-\d+",
                    re.IGNORECASE,
                )
            )

            count = automation_employees.count()

            print(f"\nPronađeno AUT zaposlenih: " f"{count}")

            if count == 0:
                break

            employee_row = automation_employees.first

            row_text = employee_row.inner_text()

            match = re.search(
                r"AUT-ZAP-\d+",
                row_text,
                re.IGNORECASE,
            )

            employee_name = match.group(0) if match else "AUT-ZAP"

            print(f"\nBrišem zaposlenog: " f"{employee_name}")

            delete_button = employee_row.locator(
                ".iui-btn.iui-icon-btn.simple.danger"
            ).first

            expect(delete_button).to_be_visible(timeout=10000)

            delete_button.click()

            self._confirm_delete()

            deleted += 1

        print(f"\nObrisano zaposlenih: " f"{deleted}")

        return deleted

    # =====================================================
    # FINALNI ASSERTI
    # =====================================================

    def assert_no_test_articles(self):
        self._open_codebook_list("Artikli")

        self._filter_with_enter(
            value="AUT-ART-",
            button_index=2,
        )

        automation_articles = self._get_automation_article_rows()

        remaining_for_cleanup = []

        for index in range(automation_articles.count()):
            current_row = automation_articles.nth(index)

            article_name = self._get_article_name_from_row(current_row)

            if article_name not in (ARTICLE_CLEANUP_EXCEPTIONS):
                remaining_for_cleanup.append(article_name)

        assert not remaining_for_cleanup, (
            "Ostali su AUT artikli koji nisu "
            "na listi izuzetaka: "
            f"{remaining_for_cleanup}"
        )

        print(
            "\nASSERT OK - nema AUT artikala "
            "za brisanje osim definisanih "
            "izuzetaka."
        )

        if ARTICLE_CLEANUP_EXCEPTIONS:
            print(
                "Cleanup izuzeci za artikle: " f"{sorted(ARTICLE_CLEANUP_EXCEPTIONS)}"
            )

    def assert_no_test_warehouses(self):
        self._open_codebook_list("Magacini")

        self._filter_with_enter(
            value="AUT-MAG",
            button_index=2,
        )

        automation_warehouses = self.page.get_by_role("row").filter(
            has_text=re.compile(
                r"AUT-MAG-\d+",
                re.IGNORECASE,
            )
        )

        remaining_for_cleanup = []

        for index in range(automation_warehouses.count()):
            row_text = automation_warehouses.nth(index).inner_text()

            match = re.search(
                r"AUT-MAG-\d+",
                row_text,
                re.IGNORECASE,
            )

            if not match:
                continue

            warehouse_name = match.group(0)

            if warehouse_name not in (WAREHOUSE_CLEANUP_EXCEPTIONS):
                remaining_for_cleanup.append(warehouse_name)

        assert not remaining_for_cleanup, (
            "Ostali su AUT magacini koji nisu "
            "na listi izuzetaka: "
            f"{remaining_for_cleanup}"
        )

        print(
            "\nASSERT OK - nema AUT magacina "
            "za brisanje osim definisanih "
            "izuzetaka."
        )

        if WAREHOUSE_CLEANUP_EXCEPTIONS:
            print(
                "Cleanup izuzeci za magacine: "
                f"{sorted(WAREHOUSE_CLEANUP_EXCEPTIONS)}"
            )

    def assert_no_test_employees(self):
        self._open_codebook_list("Zaposleni")

        self._filter_with_enter(
            value="AUT-ZAP",
            button_index=1,
        )

        automation_employees = self.page.get_by_role("row").filter(
            has_text=re.compile(
                r"AUT-ZAP-\d+",
                re.IGNORECASE,
            )
        )

        expect(automation_employees).to_have_count(0)

        print("\nASSERT OK - nema AUT zaposlenih")
