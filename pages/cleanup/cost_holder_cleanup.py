import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation


class CostHolderCleanup:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE NOSILACA TROŠKOVA
    # =====================================================

    def _open_cost_holders(self):
        self.navigation.open_codebook("Nosioci troškova")

        heading = self.page.get_by_role(
            "heading",
            name="Nosioci troškova",
            exact=True,
        )

        expect(heading).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(300)

    # =====================================================
    # FILTER AUT-CDHLD
    # =====================================================

    def _filter_automation_cost_holders(self):
        filter_button = self.page.get_by_test_id("iui-icon-button").nth(1)

        expect(filter_button).to_be_visible(timeout=10000)

        expect(filter_button).to_be_enabled(timeout=10000)

        filter_button.click()

        self.page.wait_for_timeout(300)

        filter_input = self.page.get_by_test_id("iui-text-input").nth(3)

        expect(filter_input).to_be_visible(timeout=10000)

        filter_input.click()
        filter_input.fill("AUT-CDHLD")

        apply_button = self.page.get_by_role(
            "button",
            name="Primeni filtere",
            exact=True,
        )

        expect(apply_button).to_be_visible(timeout=10000)

        apply_button.click()

        self.page.wait_for_timeout(500)

    # =====================================================
    # AUT-CDHLD REDOVI
    # =====================================================

    def _get_automation_rows(self):
        return self.page.get_by_role("row").filter(
            has_text=re.compile(
                r"AUT-CDHLD",
                re.IGNORECASE,
            )
        )

    # =====================================================
    # BRISANJE JEDNOG NOSIOCA TROŠKOVA
    # =====================================================

    def _delete_first_cost_holder(self):
        automation_rows = self._get_automation_rows()

        expect(automation_rows.first).to_be_visible(timeout=10000)

        row_text = automation_rows.first.inner_text()

        print(f"\nBrišem nosioca troškova:" f"\n{row_text}")

        delete_button = automation_rows.first.locator(
            ".iui-btn.iui-icon-btn.simple.danger"
        ).first

        expect(delete_button).to_be_visible(timeout=10000)

        delete_button.click()

        confirm_delete = self.page.get_by_role(
            "button",
            name="Obriši",
            exact=True,
        )

        expect(confirm_delete).to_be_visible(timeout=10000)

        confirm_delete.click()

        self.page.wait_for_timeout(500)

    # =====================================================
    # GLAVNI CLEANUP
    # =====================================================

    def delete_all_test_cost_holders(self):
        deleted = 0

        self._open_cost_holders()

        self._filter_automation_cost_holders()

        while True:
            automation_rows = self._get_automation_rows()

            count = automation_rows.count()

            print(f"\nPronađeno AUT-CDHLD " f"nosilaca troškova: {count}")

            if count == 0:
                break

            self._delete_first_cost_holder()

            deleted += 1

        print(f"\nUkupno obrisano nosilaca troškova: " f"{deleted}")

        return deleted

    # =====================================================
    # FINALNI ASSERT
    # =====================================================

    def assert_no_test_cost_holders(self):
        self._open_cost_holders()

        self._filter_automation_cost_holders()

        automation_rows = self._get_automation_rows()

        expect(automation_rows).to_have_count(0)

        print("\nASSERT OK - nema AUT-CDHLD " "nosilaca troškova")
