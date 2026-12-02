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
from pages.documents.prenosnica_page import PrenosnicaPage

# =====================================================
# HELPER - GENERISANJE IZLAZNE KOLIČINE
# =====================================================


def generate_outgoing_quantity(
    current_stock: int,
    remaining_outgoing_documents: int,
):
    max_quantity = min(
        50000,
        current_stock // (remaining_outgoing_documents + 2),
    )

    max_quantity = (max_quantity // 1000) * 1000

    if max_quantity < 1000:
        raise AssertionError(
            f"Nema dovoljno zalihe za sledeći "
            f"izlazni dokument. "
            f"Trenutno stanje: {current_stock}"
        )

    return random.randrange(
        1000,
        max_quantity + 1,
        1000,
    )


# =====================================================
# HELPER - FORMATIRANJE KOLIČINE
# =====================================================


def format_quantity(value: int):
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


# =====================================================
# HELPER - KREIRANJE NOSIOCA ZALIHA
# =====================================================


def create_holder(
    holder_type: str,
    unique_id: str,
    magacini,
    cost_centers,
    cost_holders,
    employee_option: str,
):
    if holder_type == "Magacin":

        holder_name = f"AUT-MAG-{unique_id}"

        magacini.create_warehouse(
            sifra=unique_id,
            naziv=holder_name,
            magacioner_option=employee_option,
            ulica=f"Ulica {unique_id}",
            grad=f"Grad {unique_id}",
        )

        return holder_name

    elif holder_type == "Mesto troška":

        holder_name = f"AUT-MTT-{unique_id}"

        cost_centers.create_cost_center(
            naziv=holder_name,
            sifra=unique_id,
        )

        return holder_name

    elif holder_type == "Nosilac troškova":

        holder_name = f"AUT-CDHLD-{unique_id}"
        holder_code = unique_id

        cost_holders.create_cost_holder(
            naziv=holder_name,
            sifra=holder_code,
        )

        return holder_name

    else:
        raise AssertionError(f"Nepodržan tip nosioca: {holder_type}")


# =====================================================
# HELPER - PROVERA ZALIHA NOSIOCA
# =====================================================


def assert_holder_stock(
    page,
    holder_name: str,
    quantity: int,
):
    quantity_display = format_quantity(quantity)

    holder_row = page.get_by_role("row").filter(has_text=holder_name)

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
        f"\nNosilac: {holder_name}"
        f"\nKoličina: {quantity_display}"
    )


# =====================================================
# HELPER - PROVERA UKUPNE ZALIHE
# =====================================================


def assert_total_stock(page, quantity: int):

    quantity_display = format_quantity(quantity)

    total_row = page.get_by_role("row").filter(has_text="Ukupno za sve")

    expect(total_row).to_be_visible(timeout=10000)

    expect(
        total_row.get_by_role(
            "cell",
            name=quantity_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(f"\nASSERT OK - ukupna zaliha: " f"{quantity_display}")


# =====================================================
# HELPER - OTVARANJE ZALIHA ARTIKLA
# =====================================================


def open_article_stock(page, artikli, article_name):

    artikli.open_article(article_name)

    supply_tab = page.get_by_test_id("iui-tab-supply")

    expect(supply_tab).to_be_visible(timeout=10000)

    supply_tab.click()


# =====================================================
# PARAMETRIZACIJA - SVIH DEVET KOMBINACIJA
# =====================================================


@pytest.mark.parametrize(
    "source_type,target_type",
    [
        ("Magacin", "Magacin"),
        ("Magacin", "Mesto troška"),
        ("Magacin", "Nosilac troškova"),
        ("Mesto troška", "Magacin"),
        ("Mesto troška", "Mesto troška"),
        ("Mesto troška", "Nosilac troškova"),
        ("Nosilac troškova", "Magacin"),
        ("Nosilac troškova", "Mesto troška"),
        ("Nosilac troškova", "Nosilac troškova"),
    ],
    ids=[
        "magacin_magacin",
        "magacin_mesto_troska",
        "magacin_nosilac_troskova",
        "mesto_troska_magacin",
        "mesto_troska_mesto_troska",
        "mesto_troska_nosilac_troskova",
        "nosilac_troskova_magacin",
        "nosilac_troskova_mesto_troska",
        "nosilac_troskova_nosilac_troskova",
    ],
)
def test_prenosnica(
    authenticated_erp_page,
    source_type,
    target_type,
):
    page = authenticated_erp_page

    unique_id = int(time.time())

    source_id = str(unique_id)
    target_id = str(unique_id + 1)
    base_warehouse_id = str(unique_id + 2)

    # =====================================================
    # PODACI ZA TEST
    # =====================================================

    employee_first_name = "AUT Test"
    employee_last_name = f"AUT-ZAP-{source_id}"

    employee_display = f"{employee_first_name} " f"{employee_last_name}"

    employee_option = (
        f"{source_id} - " f"{employee_first_name} " f"{employee_last_name}"
    )

    article_name = f"AUT-ART-{source_id}"

    initial_stock = random.randrange(
        150000,
        300001,
        1000,
    )

    source_stock = initial_stock
    target_stock = 0

    print("\n========================================")
    print(f"PRENOSNICA: {source_type} -> {target_type}")
    print("========================================")

    print(f"\nPočetna količina: " f"{format_quantity(initial_stock)}")

    # =====================================================
    # PAGE OBJECTS
    # =====================================================

    zaposleni = ZaposleniPage(page)
    magacini = MagaciniPage(page)
    artikli = ArtikliPage(page)

    cost_centers = CostCentersPage(page)
    cost_holders = CostHoldersPage(page)

    pocetno_stanje = PocetnoStanjePage(page)
    prenosnica = PrenosnicaPage(page)

    # =====================================================
    # 1. KREIRANJE ZAPOSLENOG
    # =====================================================

    print("\n========== ZAPOSLENI ==========")

    zaposleni.create_employee(
        ime=employee_first_name,
        prezime=employee_last_name,
        evidencioni_broj=source_id,
    )

    expect(
        page.get_by_text(
            source_id,
            exact=True,
        ).first
    ).to_be_visible(timeout=10000)

    # =====================================================
    # 2. KREIRANJE IZVORNOG NOSIOCA
    # =====================================================

    print("\n========== IZVORNI NOSILAC ==========")

    source_holder = create_holder(
        holder_type=source_type,
        unique_id=source_id,
        magacini=magacini,
        cost_centers=cost_centers,
        cost_holders=cost_holders,
        employee_option=employee_option,
    )

    print(f"\nIzvorni tip: {source_type}" f"\nIzvorni nosilac: {source_holder}")

    # =====================================================
    # 3. KREIRANJE CILJNOG NOSIOCA
    # =====================================================

    print("\n========== CILJNI NOSILAC ==========")

    target_holder = create_holder(
        holder_type=target_type,
        unique_id=target_id,
        magacini=magacini,
        cost_centers=cost_centers,
        cost_holders=cost_holders,
        employee_option=employee_option,
    )

    print(f"\nCiljni tip: {target_type}" f"\nCiljni nosilac: {target_holder}")

    assert source_holder != target_holder

    # =====================================================
    # 4. ODREĐIVANJE MAGACINA ZA ARTIKAL
    # =====================================================

    if source_type == "Magacin":

        article_warehouse = f"{source_id} - {source_holder}"

    elif target_type == "Magacin":

        article_warehouse = f"{target_id} - {target_holder}"

    else:

        print("\nNijedan nosilac nije Magacin." "\nKreiram dodatni magacin za artikal.")

        base_warehouse_name = f"AUT-MAG-{base_warehouse_id}"

        article_warehouse = magacini.create_warehouse(
            sifra=base_warehouse_id,
            naziv=base_warehouse_name,
            magacioner_option=employee_option,
            ulica=f"Ulica {base_warehouse_id}",
            grad=f"Grad {base_warehouse_id}",
        )

    print(f"\nMagacin za artikal: " f"{article_warehouse}")

    # =====================================================
    # 5. KREIRANJE ARTIKLA
    # =====================================================

    print("\n========== ARTIKAL ==========")

    artikli.create_article(
        sifra=source_id,
        naziv=article_name,
        magacin=article_warehouse,
    )

    # =====================================================
    # 6. POČETNO STANJE NA IZVORNOM NOSIOCU
    # =====================================================

    print("\n========== POČETNO STANJE ==========")

    pocetno_stanje.create_and_confirm(
        warehouse_name=source_holder,
        employee_name=employee_display,
        article_name=article_name,
        quantity=str(source_stock),
        holder_type=source_type,
    )

    # =====================================================
    # 7. PROVERA POČETNE ZALIHE
    # =====================================================

    open_article_stock(
        page=page,
        artikli=artikli,
        article_name=article_name,
    )

    assert_holder_stock(
        page=page,
        holder_name=source_holder,
        quantity=source_stock,
    )

    assert_total_stock(
        page=page,
        quantity=initial_stock,
    )

    # =====================================================
    # 8. GENERISANJE KOLIČINE PRENOSNICE
    # =====================================================

    transfer_quantity = generate_outgoing_quantity(
        current_stock=source_stock,
        remaining_outgoing_documents=2,
    )

    assert 0 < transfer_quantity < source_stock

    assert transfer_quantity % 1000 == 0

    print(f"\nGenerisana količina za prenos: " f"{format_quantity(transfer_quantity)}")

    # =====================================================
    # 9. KREIRANJE PRENOSNICE
    # =====================================================

    print("\n========== PRENOSNICA ==========")

    prenosnica.create_draft(
        source_warehouse=source_holder,
        target_warehouse=target_holder,
        employee_name=employee_last_name,
        source_type=source_type,
        target_type=target_type,
        note=(f"AUT Prenosnica " f"{source_type} -> {target_type}"),
    )

    # =====================================================
    # 10. NEGATIVNI TEST - POTVRDA BEZ STAVKI
    # =====================================================

    print("\n========== POTVRDA BEZ STAVKI ==========")

    prenosnica.assert_cannot_confirm_without_items()

    # =====================================================
    # 11. DODAVANJE STAVKE
    # =====================================================

    prenosnica.add_item(
        article_name=article_name,
        quantity=transfer_quantity,
    )

    # =====================================================
    # 12. POTVRĐIVANJE PRENOSNICE
    # =====================================================

    prenosnica.confirm()

    # =====================================================
    # 13. RAČUNANJE OČEKIVANIH ZALIHA
    # =====================================================

    source_stock -= transfer_quantity
    target_stock += transfer_quantity

    print(
        f"\n========== OČEKIVANO STANJE =========="
        f"\nIzvorni nosilac: {source_holder}"
        f"\nZaliha: {format_quantity(source_stock)}"
        f"\nCiljni nosilac: {target_holder}"
        f"\nZaliha: {format_quantity(target_stock)}"
        f"\nUkupno: {format_quantity(initial_stock)}"
    )

    # =====================================================
    # 14. PROVERA ZALIHA POSLE PRENOSNICE
    # =====================================================

    open_article_stock(
        page=page,
        artikli=artikli,
        article_name=article_name,
    )

    # Izvorni nosilac

    assert_holder_stock(
        page=page,
        holder_name=source_holder,
        quantity=source_stock,
    )

    # Ciljni nosilac

    assert_holder_stock(
        page=page,
        holder_name=target_holder,
        quantity=target_stock,
    )

    # Ukupna količina

    assert_total_stock(
        page=page,
        quantity=initial_stock,
    )

    # =====================================================
    # FINALNI REZULTAT
    # =====================================================

    print("\n========================================")
    print(f"PRENOSNICA: {source_type} -> {target_type}")
    print("USPEŠNO TESTIRANA")
    print("========================================")

    print(
        f"\nArtikal: {article_name}"
        f"\nPreneta količina: "
        f"{format_quantity(transfer_quantity)}"
        f"\nIzvorni nosilac: {source_holder}"
        f"\nPreostala zaliha: "
        f"{format_quantity(source_stock)}"
        f"\nCiljni nosilac: {target_holder}"
        f"\nNova zaliha: "
        f"{format_quantity(target_stock)}"
        f"\nUkupna zaliha: "
        f"{format_quantity(initial_stock)}"
    )
