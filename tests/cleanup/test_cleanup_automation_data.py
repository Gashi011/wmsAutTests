from pages.cleanup.automation_cleanup import (
    AutomationCleanup,
)

from pages.cleanup.supply_holder_cleanup import (
    SupplyHolderCleanup,
)

from pages.cleanup.cost_holder_cleanup import (
    CostHolderCleanup,
)


def test_cleanup_automation_data(authenticated_erp_page):
    page = authenticated_erp_page

    cleanup = AutomationCleanup(page)

    supply_holder_cleanup = SupplyHolderCleanup(page)

    cost_holder_cleanup = CostHolderCleanup(page)

    # =====================================================
    # ARTIKLI
    # =====================================================

    print("\n========== CLEANUP ARTIKALA ==========")

    deleted_articles = cleanup.delete_all_test_articles()

    # =====================================================
    # MAGACINI
    # =====================================================

    print("\n========== CLEANUP MAGACINA ==========")

    deleted_warehouses = cleanup.delete_all_test_warehouses()

    # =====================================================
    # ZAPOSLENI
    # =====================================================

    print("\n========== CLEANUP ZAPOSLENIH ==========")

    deleted_employees = cleanup.delete_all_test_employees()

    # =====================================================
    # NOSIOCI ZALIHA
    # =====================================================

    print("\n========== CLEANUP NOSILACA ZALIHA ==========")

    deleted_supply_holders = supply_holder_cleanup.delete_all_test_supply_holders()

    # =====================================================
    # NOSIOCI TROŠKOVA AUT-CDHLD
    # =====================================================

    print("\n========== CLEANUP NOSILACA TROŠKOVA ==========")

    deleted_cost_holders = cost_holder_cleanup.delete_all_test_cost_holders()

    # =====================================================
    # FINALNA PROVERA
    # =====================================================

    print("\n========== FINALNA PROVERA ==========")

    cleanup.assert_no_test_articles()

    cleanup.assert_no_test_warehouses()

    cleanup.assert_no_test_employees()

    cost_holder_cleanup.assert_no_test_cost_holders()

    supply_holder_cleanup.assert_no_test_supply_holders()

    # =====================================================
    # REZULTAT
    # =====================================================

    print("\n========== CLEANUP ZAVRŠEN ==========")

    print(f"\nArtikli obrisani: " f"{deleted_articles}")

    print(f"Magacini obrisani: " f"{deleted_warehouses}")

    print(f"Zaposleni obrisani: " f"{deleted_employees}")

    print(f"Nosioci zaliha obrisani: " f"{deleted_supply_holders}")

    print(f"Nosioci troškova obrisani: " f"{deleted_cost_holders}")
