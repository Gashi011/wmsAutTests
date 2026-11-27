import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class SupplyHolderCleanup:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE NOSILACA ZALIHA
    # =====================================================

    def _open_supply_holders(self):
        self.navigation.open_codebook("Nosioci zaliha")

        heading = self.page.get_by_role(
            "heading",
            name="Nosioci zaliha",
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # FILTER AUT-MAG
    # =====================================================

    def _filter_automation_supply_holders(self):
        filter_button = self.page.get_by_test_id("iui-icon-button").nth(2)

        expect(filter_button).to_be_visible(timeout=10000)

        expect(filter_button).to_be_enabled(timeout=10000)

        filter_button.click()

        filter_input = self.page.get_by_role(
            "textbox",
            name="Unesite...",
        )

        expect(filter_input).to_be_visible(timeout=10000)

        filter_input.click()
        filter_input.fill("AUT-MAG")

        apply_button = self.page.get_by_role(
            "button",
            name="Primeni filtere",
            exact=True,
        )

        expect(apply_button).to_be_visible(timeout=10000)

        apply_button.click()

        self.page.wait_for_timeout(500)

    # =====================================================
    # AUT-MAG REDOVI
    # =====================================================

    def _get_automation_rows(self):
        return self.page.get_by_role("row").filter(
            has_text=re.compile(
                r"AUT-MAG",
                re.IGNORECASE,
            )
        )

    # =====================================================
    # SELEKTUJ SVE NA TRENUTNOJ STRANI
    # =====================================================

    def _select_all_visible_rows(self):
        header_row = self.page.get_by_role(
            "row",
            name=re.compile(
                r"Tip nosioca zaliha.*Nosilac",
                re.IGNORECASE,
            ),
        )

        expect(header_row).to_be_visible(timeout=10000)

        checkbox_input = header_row.get_by_test_id("iui-checkbox-input")

        checkbox_box = header_row.get_by_test_id("iui-checkbox-box")

        expect(checkbox_box).to_be_visible(timeout=10000)

        if not checkbox_input.is_checked():
            checkbox_box.click()

        try:
            expect(checkbox_input).to_be_checked(timeout=3000)

        except AssertionError:
            # Fallback ako klik na vizuelni checkbox
            # nije promenio input stanje.
            checkbox_input.check(force=True)

            expect(checkbox_input).to_be_checked(timeout=3000)

        print("\nSelektovani svi prikazani " "AUT-MAG nosioci zaliha.")

    # =====================================================
    # MASOVNO BRISANJE
    # =====================================================

    def _bulk_delete_selected(self):
        bulk_actions_button = self.page.get_by_test_id("iui-icon-button").nth(1)

        expect(bulk_actions_button).to_be_visible(timeout=10000)

        expect(bulk_actions_button).to_be_enabled(timeout=10000)

        bulk_actions_button.click()

        self.page.wait_for_timeout(200)

        menu_items = self.page.get_by_test_id("iui-menu-item-label")

        delete_menu_item = menu_items.filter(
            has_text=re.compile(
                r"Obri",
                re.IGNORECASE,
            )
        )

        if delete_menu_item.count() > 0:
            delete_menu_item.first.click()
        else:
            # Codegen je pokazao jedan menu item bez
            # eksplicitnog accessible name-a.
            expect(menu_items.first).to_be_visible(timeout=5000)

            menu_items.first.click()

        confirm_delete = self.page.get_by_role(
            "button",
            name="Obriši",
            exact=True,
        )

        expect(confirm_delete).to_be_visible(timeout=10000)

        confirm_delete.click()

        self.page.wait_for_timeout(700)

    # =====================================================
    # GLAVNI CLEANUP
    # =====================================================

    def delete_all_test_supply_holders(self):
        deleted_total = 0
        batch_number = 0

        while True:
            batch_number += 1

            self._open_supply_holders()

            self._filter_automation_supply_holders()

            automation_rows = self._get_automation_rows()

            visible_count = automation_rows.count()

            print(f"\nAUT-MAG nosioci zaliha " f"na strani: {visible_count}")

            if visible_count == 0:
                break

            print(
                f"\nBrišem grupu #{batch_number}: " f"{visible_count} nosilaca zaliha."
            )

            self._select_all_visible_rows()

            self._bulk_delete_selected()

            deleted_total += visible_count

            print(f"\nObrisano u grupi #{batch_number}: " f"{visible_count}")

            print(f"Ukupno obrisano do sada: " f"{deleted_total}")

            # Petlja se vraća na početak:
            # ponovo otvara šifarnik,
            # ponovo filtrira AUT-MAG
            # i proverava da li postoji sledećih 25.

        print(f"\nUkupno obrisano AUT-MAG " f"nosilaca zaliha: " f"{deleted_total}")

        return deleted_total

    # =====================================================
    # FINALNI ASSERT
    # =====================================================

    def assert_no_test_supply_holders(self):
        self._open_supply_holders()

        self._filter_automation_supply_holders()

        automation_rows = self._get_automation_rows()

        expect(automation_rows).to_have_count(0)

        print("\nASSERT OK - nema AUT-MAG " "nosilaca zaliha")
