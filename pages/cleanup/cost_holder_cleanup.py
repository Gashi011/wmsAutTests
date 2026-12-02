import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation

# Izuzeci se definišu identifikatorom, npr. {"1796135362"}.
# Isti izuzetak važi za stari i novi format.
COST_HOLDER_CLEANUP_EXCEPTIONS = set()


# Primer:
# COST_HOLDER_CLEANUP_EXCEPTIONS = {"1796135362"}


class CostHolderCleanup:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    def _open_cost_holders(self):
        self.navigation.open_codebook("Nosioci troškova")

        heading = self.page.get_by_role("heading", name="Nosioci troškova", exact=True)
        expect(heading).to_be_visible(timeout=10000)
        expect(self.page.get_by_role("table")).to_be_visible(timeout=10000)
        expect(self.page.get_by_text("Strana:", exact=True)).to_be_visible(
            timeout=10000
        )
        self.page.wait_for_timeout(500)

    # =====================================================
    # STARI I NOVI FORMAT NOSIOCA TROŠKOVA
    # =====================================================

    @staticmethod
    def _get_automation_id(naziv: str, sifra: str):
        naziv = naziv.strip()
        sifra = sifra.strip()

        new_format = re.fullmatch(r"AUT-CDHLD-(\d+)", naziv)
        if new_format and sifra == new_format.group(1):
            return new_format.group(1)

        old_format = re.fullmatch(r"AUT Cost Holder (\d+)", naziv)
        if old_format and sifra == f"AUT-CDHLD-{old_format.group(1)}":
            return old_format.group(1)

        return None

    def _data_rows(self):
        return (
            self.page.get_by_role("table")
            .get_by_role("row")
            .filter(has=self.page.get_by_role("cell"))
        )

    def _row_by_identity(self, naziv: str, sifra: str):
        return (
            self._data_rows()
            .filter(has=self.page.get_by_role("cell", name=naziv, exact=True))
            .filter(has=self.page.get_by_role("cell", name=sifra, exact=True))
        )

    def _get_automation_holders(self):
        holders = []
        for row in self._data_rows().all():
            cells = row.get_by_role("cell")
            if cells.count() < 2:
                continue

            naziv = cells.nth(0).inner_text().strip()
            sifra = cells.nth(1).inner_text().strip()
            identifier = self._get_automation_id(naziv, sifra)

            if identifier is None:
                continue
            if identifier in COST_HOLDER_CLEANUP_EXCEPTIONS:
                print(f"\nPRESKAČEM cleanup izuzetak: {naziv} / {sifra}")
                continue

            holders.append((naziv, sifra))

        return holders

    # =====================================================
    # PAGINACIJA - PRETRAGA SVIH STRANICA BEZ FILTERA
    # =====================================================

    def _pagination(self):
        # Najbliži zajednički kontejner oznake Strana:,
        # dva dugmeta za listanje i jednog inputa.
        pagination = self.page.get_by_text("Strana:", exact=True).locator(
            "xpath=ancestor::*[count(.//button)=2 and count(.//input)=1][1]"
        )
        expect(pagination).to_have_count(1, timeout=10000)
        expect(pagination.get_by_role("textbox")).to_have_count(1)
        expect(pagination.get_by_role("button")).to_have_count(2)
        return pagination

    def _change_page(self, direction: int):
        assert direction in (-1, 1)
        pagination = self._pagination()
        page_input = pagination.get_by_role("textbox")
        current_page = int(page_input.input_value())
        button = pagination.get_by_role("button").nth(0 if direction == -1 else 1)
        expect(button).to_be_visible(timeout=10000)

        if not button.is_enabled():
            return False

        # Sačuvaj identitet prvog reda pre promene stranice.
        old_rows = self._data_rows()
        old_identity = None
        if old_rows.count() > 0:
            cells = old_rows.first.get_by_role("cell")
            if cells.count() >= 2:
                name = cells.nth(0).inner_text().strip()
                code = cells.nth(1).inner_text().strip()
                if name and code:
                    old_identity = (name, code)

        button.click()
        expect(page_input).to_have_value(str(current_page + direction), timeout=10000)

        if old_identity is not None:
            expect(self._row_by_identity(*old_identity)).to_have_count(0, timeout=10000)

        self.page.wait_for_timeout(300)
        return True

    def _go_to_first_page(self):
        while self._change_page(-1):
            pass
        expect(self._pagination().get_by_role("textbox")).to_have_value("1")

    def _find_next_automation_holder(self):
        self._go_to_first_page()

        while True:
            holders = self._get_automation_holders()
            if holders:
                return holders[0]

            if not self._change_page(1):
                return None

    # =====================================================
    # BRISANJE JEDNOG NOSIOCA TROŠKOVA
    # =====================================================

    def _delete_cost_holder(self, naziv: str, sifra: str):
        identifier = self._get_automation_id(naziv, sifra)
        assert identifier is not None, f"Nije AUT nosilac: {naziv} / {sifra}"
        assert identifier not in COST_HOLDER_CLEANUP_EXCEPTIONS

        row = self._row_by_identity(naziv, sifra)
        expect(row).to_have_count(1, timeout=10000)
        expect(row).to_be_visible(timeout=10000)
        expect(row.get_by_role("cell").nth(0)).to_have_text(naziv)
        expect(row.get_by_role("cell").nth(1)).to_have_text(sifra)

        print(f"\nBrišem nosioca troškova:\nNaziv: {naziv}\nŠifra: {sifra}")
        delete_button = row.locator(".iui-btn.iui-icon-btn.simple.danger").first
        expect(delete_button).to_be_visible(timeout=10000)
        expect(delete_button).to_be_enabled(timeout=10000)
        delete_button.click()

        confirm_delete = self.page.get_by_role("button", name="Obriši", exact=True)
        expect(confirm_delete).to_be_visible(timeout=10000)
        confirm_delete.click()

        # Brojimo brisanje samo ako potvrda nestane i reda više nema.
        expect(confirm_delete).to_be_hidden(timeout=10000)
        expect(row).to_have_count(0, timeout=10000)
        self.page.wait_for_timeout(300)
        print(f"\nASSERT OK - red više nije prikazan: {naziv} / {sifra}")

    # =====================================================
    # GLAVNI CLEANUP
    # =====================================================

    def delete_all_test_cost_holders(self):
        self._open_cost_holders()
        deleted = 0
        attempted = set()

        while True:
            holder = self._find_next_automation_holder()
            if holder is None:
                break

            assert holder not in attempted, (
                f"Nosilac je ponovo pronađen posle brisanja: {holder}. "
                "Cleanup je zaustavljen."
            )
            attempted.add(holder)
            self._delete_cost_holder(*holder)
            deleted += 1

        print(f"\nUkupno obrisano nosilaca troškova: {deleted}")
        return deleted

    # =====================================================
    # FINALNI ASSERT - OBA FORMATA
    # =====================================================

    def assert_no_test_cost_holders(self):
        self._open_cost_holders()
        remaining = self._find_next_automation_holder()
        assert remaining is None, f"Preostao AUT nosilac troškova: {remaining}"
        print("\nASSERT OK - nema AUT nosilaca troškova osim izuzetaka.")
