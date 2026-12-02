import re

from playwright.sync_api import Page, expect

from pages.navigation import Navigation

# =====================================================
# CLEANUP IZUZECI
# =====================================================

COST_CENTER_CLEANUP_EXCEPTIONS = set()

# Primer:
# COST_CENTER_CLEANUP_EXCEPTIONS = {
#     "AUT-MTT-1796128943",
# }


class CostCenterCleanup:
    def __init__(self, page: Page):
        self.page = page
        self.navigation = Navigation(page)

    # =====================================================
    # OTVARANJE MESTA TROŠKA
    # =====================================================

    def open(self):
        self.navigation.open_codebook("Mesto troška")

        create_button = self.page.get_by_role(
            "button",
            name="Kreiraj",
            exact=True,
        )

        expect(create_button).to_be_visible(timeout=10000)

        self.page.wait_for_timeout(500)

    # =====================================================
    # PRONALAŽENJE AUT MESTA TROŠKA
    # =====================================================

    def _get_automation_cost_centers(self):
        automation_items = self.page.get_by_text(re.compile(r"^AUT-MTT-\d+$"))

        names = automation_items.all_text_contents()

        return list(
            dict.fromkeys(
                name.strip()
                for name in names
                if re.fullmatch(
                    r"AUT-MTT-\d+",
                    name.strip(),
                )
            )
        )

    # =====================================================
    # BRISANJE SVIH AUT MESTA TROŠKA
    # =====================================================

    def delete_all_test_cost_centers(self):
        deleted = 0

        self.open()

        print("\n========== CLEANUP MESTA TROŠKA ==========")

        while True:

            automation_items = self._get_automation_cost_centers()

            remaining_items = [
                name
                for name in automation_items
                if name not in COST_CENTER_CLEANUP_EXCEPTIONS
            ]

            print(
                f"\nPronađeno AUT mesta troška " f"za brisanje: {len(remaining_items)}"
            )

            if not remaining_items:
                break

            cost_center_name = remaining_items[0]

            print(f"\nBrišem mesto troška: " f"{cost_center_name}")

            # =============================================
            # ODABIR MESTA TROŠKA
            # =============================================

            cost_center = self.page.get_by_text(
                cost_center_name,
                exact=True,
            )

            expect(cost_center).to_be_visible(timeout=10000)

            cost_center.scroll_into_view_if_needed()

            cost_center.click()

            # =============================================
            # BRISANJE
            # =============================================

            delete_button = self.page.get_by_role(
                "button",
                name="Obriši",
                exact=True,
            )

            expect(delete_button).to_be_visible(timeout=10000)

            expect(delete_button).to_be_enabled(timeout=10000)

            delete_button.click()

            # =============================================
            # POTVRDA BRISANJA
            # =============================================

            dialog = self.page.get_by_test_id("iui-dialog-container").filter(
                visible=True
            )

            expect(dialog).to_be_visible(timeout=10000)

            confirm_delete = dialog.get_by_role(
                "button",
                name="Obriši",
                exact=True,
            )

            expect(confirm_delete).to_be_visible(timeout=10000)

            confirm_delete.click()

            # =============================================
            # PROVERA USPEŠNOG BRISANJA
            # =============================================

            expect(dialog).to_be_hidden(timeout=10000)

            expect(
                self.page.get_by_text(
                    cost_center_name,
                    exact=True,
                )
            ).to_have_count(0, timeout=10000)

            deleted += 1

            print(f"\nASSERT OK - mesto troška obrisano: " f"{cost_center_name}")

        print(f"\nUkupno obrisano mesta troška: {deleted}")

        return deleted

    # =====================================================
    # FINALNA PROVERA
    # =====================================================

    def assert_no_test_cost_centers(self):
        self.open()

        automation_items = self._get_automation_cost_centers()

        remaining_items = [
            name
            for name in automation_items
            if name not in COST_CENTER_CLEANUP_EXCEPTIONS
        ]

        assert not remaining_items, "Preostala AUT mesta troška:\n - " + "\n - ".join(
            remaining_items
        )

        print(
            "\nASSERT OK - nema preostalih AUT mesta troška "
            "osim definisanih izuzetaka."
        )
