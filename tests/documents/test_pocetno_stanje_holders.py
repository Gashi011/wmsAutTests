import random
import time

import pytest

from playwright.sync_api import expect

from pages.codebooks.zaposleni_page import ZaposleniPage
from pages.codebooks.magacini_page import MagaciniPage
from pages.codebooks.artikli_page import ArtikliPage
from pages.codebooks.cost_centers_page import CostCentersPage
from pages.codebooks.cost_holders_page import CostHoldersPage

from pages.documents.pocetno_stanje_page import PocetnoStanjePage


@pytest.mark.parametrize(
    "holder_type",
    [
        "Mesto troška",
        "Nosilac troškova",
    ],
    ids=[
        "mesto_troska",
        "nosilac_troskova",
    ],
)
def test_pocetno_stanje_holders(
    authenticated_erp_page,
    holder_type,
):
    page = authenticated_erp_page

    unique_id = str(int(time.time()))

    employee_first_name = "AUT Test"
    employee_last_name = f"AUT-ZAP-{unique_id}"

    employee_option = (
        f"{unique_id} - " f"{employee_first_name} " f"{employee_last_name}"
    )

    warehouse_name = f"AUT-MAG-{unique_id}"
    article_name = f"AUT-ART-{unique_id}"

    quantity = random.randrange(
        150000,
        300001,
        1000,
    )

    quantity_display = (
        f"{quantity:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

    zaposleni = ZaposleniPage(page)
    magacini = MagaciniPage(page)
    artikli = ArtikliPage(page)

    cost_centers = CostCentersPage(page)
    cost_holders = CostHoldersPage(page)

    pocetno_stanje = PocetnoStanjePage(page)

    print("\n========================================")
    print(f"POČETNO STANJE - {holder_type}")
    print("========================================")

    # =====================================================
    # 1. ZAPOSLENI
    # =====================================================

    zaposleni.create_employee(
        ime=employee_first_name,
        prezime=employee_last_name,
        evidencioni_broj=unique_id,
    )

    # =====================================================
    # 2. MAGACIN
    # =====================================================

    created_warehouse = magacini.create_warehouse(
        sifra=unique_id,
        naziv=warehouse_name,
        magacioner_option=employee_option,
        ulica=f"Ulica {unique_id}",
        grad=f"Grad {unique_id}",
    )

    # =====================================================
    # 3. NOSILAC ZALIHA
    # =====================================================

    if holder_type == "Mesto troška":

        holder_name = f"AUT-MTT-{unique_id}"
        holder_code = unique_id

        cost_centers.create_cost_center(
            naziv=holder_name,
            sifra=holder_code,
        )

        holder_option = holder_name

    elif holder_type == "Nosilac troškova":

        holder_name = f"AUT-CDHLD-{unique_id}"
        holder_code = unique_id

        cost_holders.create_cost_holder(
            naziv=holder_name,
            sifra=holder_code,
        )

        holder_option = holder_name

    else:
        raise AssertionError(f"Nepodržan tip nosioca: {holder_type}")

    print(f"\nTip nosioca: {holder_type}")
    print(f"Naziv nosioca: {holder_name}")
    print(f"Šifra nosioca: {holder_code}")

    # =====================================================
    # 4. ARTIKAL
    # =====================================================

    artikli.create_article(
        sifra=unique_id,
        naziv=article_name,
        magacin=created_warehouse,
    )

    # =====================================================
    # 5. POČETNO STANJE
    # =====================================================

    pocetno_stanje.create_and_confirm(
        warehouse_name=holder_option,
        employee_name=(f"{employee_first_name} " f"{employee_last_name}"),
        article_name=article_name,
        quantity=str(quantity),
        holder_type=holder_type,
    )

    # =====================================================
    # 6. PROVERA ZALIHA
    # =====================================================

    artikli.open_article(article_name)

    supply_tab = page.get_by_test_id("iui-tab-supply")

    expect(supply_tab).to_be_visible(timeout=10000)

    supply_tab.click()

    holder_row = page.get_by_role("row").filter(has_text=holder_option)

    expect(holder_row).to_be_visible(timeout=10000)

    expect(
        holder_row.get_by_role(
            "cell",
            name=quantity_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(
        f"\nASSERT OK - zaliha nosioca:"
        f"\nTip: {holder_type}"
        f"\nNosilac: {holder_name}"
        f"\nKoličina: {quantity_display}"
    )

    # =====================================================
    # 7. PROVERA UKUPNE KOLIČINE
    # =====================================================

    total_row = page.get_by_role("row").filter(has_text="Ukupno za sve")

    expect(total_row).to_be_visible(timeout=10000)

    expect(
        total_row.get_by_text(
            quantity_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(f"\nASSERT OK - ukupna zaliha: " f"{quantity_display}")

    print("\n========================================")
    print(f"POČETNO STANJE - {holder_type}")
    print("USPEŠNO TESTIRANO")
    print("========================================")
