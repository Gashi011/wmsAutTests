import re
import time
import random

from playwright.sync_api import expect

from pages.codebooks.zaposleni_page import ZaposleniPage
from pages.codebooks.magacini_page import MagaciniPage
from pages.codebooks.artikli_page import ArtikliPage
from pages.documents.pocetno_stanje_page import PocetnoStanjePage
from pages.codebooks.cost_holders_page import CostHoldersPage
from pages.documents.izdatnica_page import IzdatnicaPage
from pages.documents.prijemnica_od_dobavljaca_page import PrijemnicaOdDobavljacaPage
from pages.documents.dokument_o_povecanju_page import DokumentOPovecanjuPage
from pages.documents.visak_page import VisakPage
from pages.codebooks.cost_centers_page import CostCentersPage


def test_create_employee_warehouse_and_article(authenticated_erp_page):
    page = authenticated_erp_page

    unique_id = str(int(time.time()))

    employee_first_name = "AUT Test"
    employee_last_name = f"AUT-ZAP-{unique_id}"

    warehouse_name = f"AUT-MAG-{unique_id}"
    article_name = f"AUT-ART-{unique_id}"

    cost_holder_name = f"AUT-CDHLD-{unique_id}"

    cost_holder_code = unique_id

    cost_center_name = f"AUT-MTT-{unique_id}"

    cost_center_code = unique_id

    quantity_value = random.randrange(5000, 500001, 100)

    quantity = str(quantity_value)

    quantity_display = (
        f"{quantity_value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

    print(f"\nGenerisana količina: " f"{quantity} -> {quantity_display}")

    zaposleni = ZaposleniPage(page)
    magacini = MagaciniPage(page)
    artikli = ArtikliPage(page)
    pocetno_stanje = PocetnoStanjePage(page)
    cost_holders = CostHoldersPage(page)
    cost_centers = CostCentersPage(page)
    izdatnica = IzdatnicaPage(page)
    prijemnica_dobavljac = PrijemnicaOdDobavljacaPage(page)
    dokument_o_povecanju = DokumentOPovecanjuPage(page)
    visak = VisakPage(page)

    # =====================================================
    # 1. ZAPOSLENI
    # =====================================================

    zaposleni.create_employee(
        ime=employee_first_name, prezime=employee_last_name, evidencioni_broj=unique_id
    )

    expect(page.get_by_text(unique_id, exact=True).first).to_be_visible(timeout=10000)

    print(f"\nASSERT OK - zaposleni postoji: {unique_id}")

    # =====================================================
    # 2. MAGACIN
    # =====================================================

    created_warehouse = magacini.create_warehouse(
        sifra=unique_id,
        naziv=warehouse_name,
        magacioner_option=(
            f"{unique_id} - " f"{employee_first_name} " f"{employee_last_name}"
        ),
        ulica=f"Ulica {unique_id}",
        grad=f"Grad {unique_id}",
    )

    page.get_by_role("link", name="Magacini", exact=True).click()

    expect(page).to_have_url(re.compile(r"/warehouses"), timeout=10000)

    expect(page.get_by_text(warehouse_name, exact=True).first).to_be_visible(
        timeout=10000
    )

    print(f"\nASSERT OK - magacin postoji: {warehouse_name}")

    # =====================================================
    # 3. ARTIKAL
    # =====================================================

    artikli.create_article(
        sifra=unique_id, naziv=article_name, magacin=created_warehouse
    )

    page.get_by_role("link", name="Artikli", exact=True).click()

    expect(page).to_have_url(re.compile(r"/products"), timeout=10000)

    expect(page.get_by_text(article_name, exact=True).first).to_be_visible(
        timeout=10000
    )

    print(f"\nASSERT OK - artikal postoji: {article_name}")

    # =====================================================
    # 3.1. MESTO TROŠKA
    # =====================================================

    print("\n========== MESTO TROŠKA ==========")

    cost_centers.create_cost_center(
        naziv=cost_center_name,
        sifra=cost_center_code,
    )

    expect(
        page.get_by_text(
            cost_center_name,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(
        f"\nASSERT OK - mesto troška postoji:"
        f"\nNaziv: {cost_center_name}"
        f"\nŠifra: {cost_center_code}"
    )

    # =====================================================
    # 4. NOSILAC TROŠKOVA
    # =====================================================

    cost_holders.create_cost_holder(
        naziv=cost_holder_name,
        sifra=cost_holder_code,
    )

    expect(
        page.get_by_text(
            cost_holder_name,
            exact=True,
        ).first
    ).to_be_visible(timeout=10000)

    print(f"\nASSERT OK - nosilac troškova postoji: " f"{cost_holder_code}")

    # =====================================================
    # 5. IZDATNICA - POKUŠAJ BEZ ZALIHE
    # =====================================================

    warehouse_option = f"{unique_id} - {warehouse_name}"

    employee_option = (
        f"{unique_id} - " f"{employee_first_name} " f"{employee_last_name}"
    )

    izdatnica_url = izdatnica.create_draft(
        warehouse_name=warehouse_name,
        employee_name=employee_last_name,
        cost_holder_code=cost_holder_name,
    )

    izdatnica.attempt_without_stock(
        article_name=article_name,
        quantity="5000",
    )

    # =====================================================
    # 5. POČETNO STANJE
    # =====================================================

    employee_display = f"{employee_first_name} {employee_last_name}"

    pocetno_stanje.create_and_confirm(
        warehouse_name=warehouse_name,
        employee_name=employee_display,
        article_name=article_name,
        quantity=quantity,
    )

    print("\nASSERT OK - početno stanje kreirano i potvrđeno")

    # =====================================================
    # 7. IZDATNICA - TEST KOLIČINE
    # =====================================================

    excessive_quantity_value = quantity_value + 1000

    valid_issue_quantity_value = quantity_value - 1000

    izdatnica.open_existing(izdatnica_url)

    izdatnica.add_item_after_stock(
        article_name=article_name,
        excessive_quantity=str(excessive_quantity_value),
        valid_quantity=str(valid_issue_quantity_value),
    )

    izdatnica.confirm_document()

    # =====================================================
    # 8. PROVERA ZALIHE I ROBNE KARTICE
    # =====================================================

    remaining_quantity_value = quantity_value - valid_issue_quantity_value
    warehouse_stock = remaining_quantity_value

    remaining_quantity_display = (
        f"{remaining_quantity_value:,.2f}".replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    issue_quantity_display = (
        f"{valid_issue_quantity_value:,.2f}".replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    print("\n========== PROVERA ARTIKLA POSLE IZDATNICE ==========")

    print(f"\nPočetno stanje: {quantity_display}")

    print(f"Izdata količina: {issue_quantity_display}")

    print(f"Očekivano stanje: {remaining_quantity_display}")

    # =====================================================
    # 9. POVRATAK NA ARTIKAL
    # =====================================================

    page.get_by_text(
        "Šifarnici",
        exact=True,
    ).click()

    articles_link = page.get_by_role(
        "link",
        name="Artikli",
        exact=True,
    )

    expect(articles_link).to_be_visible(timeout=10000)

    articles_link.click()

    article_cell = page.get_by_role(
        "cell",
        name=article_name,
        exact=True,
    )

    expect(article_cell).to_be_visible(timeout=10000)

    article_cell.click()

    # =====================================================
    # 10. ZALIHE
    # =====================================================

    supply_tab = page.get_by_test_id("iui-tab-supply")

    expect(supply_tab).to_be_visible(timeout=10000)

    supply_tab.click()

    print("\nProveravam Zalihe...")

    # =====================================================
    # 11. MAGACIN - PREOSTALO STANJE
    # =====================================================

    warehouse_row = page.get_by_role("row").filter(has_text=warehouse_name)

    expect(warehouse_row).to_be_visible(timeout=10000)

    expect(
        warehouse_row.get_by_text(
            remaining_quantity_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    expect(
        warehouse_row.get_by_text(
            "Skladište – zaliha",
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    expect(
        warehouse_row.get_by_text(
            "Kom",
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(
        f"\nASSERT OK - magacin {warehouse_name} "
        f"ima završno stanje "
        f"{remaining_quantity_display}"
    )

    # =====================================================
    # 12. NOSILAC TROŠKOVA - IZDATA KOLIČINA
    # =====================================================

    cost_holder_row = page.get_by_role("row").filter(has_text=cost_holder_name)

    expect(cost_holder_row).to_be_visible(timeout=10000)

    expect(
        cost_holder_row.get_by_text(
            issue_quantity_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    expect(
        cost_holder_row.get_by_text(
            "Kom",
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(
        f"\nASSERT OK - nosilac troškova "
        f"{cost_holder_name} ima količinu "
        f"{issue_quantity_display}"
    )

    # =====================================================
    # 13. UKUPNO
    # =====================================================

    total_row = page.get_by_role("row").filter(has_text="Ukupno za sve")

    expect(total_row).to_be_visible(timeout=10000)

    expect(
        total_row.get_by_text(
            quantity_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(f"\nASSERT OK - ukupna količina ostaje " f"{quantity_display}")

    # =====================================================
    # 14. PRIJEMNICA OD DOBAVLJAČA
    # =====================================================

    supplier_receipt_quantity = 100000

    invoice_number = f"AUT-FAK-{unique_id}"

    dispatch_number = f"AUT-OTP-{unique_id}"

    prijemnica_dobavljac.create_and_confirm(
        warehouse_name=warehouse_name,
        employee_name=employee_last_name,
        article_name=article_name,
        quantity=str(supplier_receipt_quantity),
        supplier_name="GoatPrints",
        invoice_number=invoice_number,
        dispatch_number=dispatch_number,
    )

    supplier_receipt_heading = (
        page.get_by_role("heading")
        .filter(has_text=re.compile(r"MAGPOD-\d+/\d{4}"))
        .first
    )

    expect(supplier_receipt_heading).to_be_visible(timeout=10000)

    supplier_receipt_heading_text = supplier_receipt_heading.inner_text()

    supplier_receipt_match = re.search(
        r"MAGPOD-\d+/\d{4}",
        supplier_receipt_heading_text,
    )

    if not supplier_receipt_match:
        raise AssertionError("Nije pronađen broj " "Prijemnice od dobavljača.")

    supplier_receipt_number = supplier_receipt_match.group(0)

    print(f"\nBroj kreirane Prijemnice: " f"{supplier_receipt_number}")

    warehouse_stock += supplier_receipt_quantity

    warehouse_stock_display = (
        f"{warehouse_stock:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

    print("\n========== STANJE POSLE PRIJEMNICE ==========")

    print(f"Prijemnica: +" f"{supplier_receipt_quantity}")

    print(f"Stanje magacina: " f"{warehouse_stock_display}")

    # =====================================================
    # 15. PROVERA POSLE PRIJEMNICE OD DOBAVLJAČA
    # =====================================================

    page.get_by_text(
        "Šifarnici",
        exact=True,
    ).click()

    page.get_by_role(
        "link",
        name="Artikli",
        exact=True,
    ).click()

    article_cell = page.get_by_role(
        "cell",
        name=article_name,
        exact=True,
    )

    expect(article_cell).to_be_visible(timeout=10000)

    article_cell.click()

    supply_tab = page.get_by_test_id("iui-tab-supply")

    expect(supply_tab).to_be_visible(timeout=10000)

    supply_tab.click()

    warehouse_row = page.get_by_role("row").filter(has_text=warehouse_name)

    expect(warehouse_row).to_be_visible(timeout=10000)

    expect(
        warehouse_row.get_by_text(
            warehouse_stock_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(
        f"\nASSERT OK - nakon Prijemnice "
        f"stanje magacina je "
        f"{warehouse_stock_display}"
    )

    stock_history_tab = page.get_by_test_id("iui-tab-stockHistory")

    expect(stock_history_tab).to_be_visible(timeout=10000)

    stock_history_tab.click()

    print("\nOtvorena Robna kartica " "nakon Prijemnice od dobavljača.")

    # =====================================================
    # 16. DOKUMENT O POVEĆANJU
    # =====================================================

    increase_quantity = 50000

    increase_invoice_number = f"AUT-POV-FAK-{unique_id}"

    increase_document = dokument_o_povecanju.create_and_confirm(
        warehouse_name=warehouse_name,
        employee_name=employee_last_name,
        supplier_name="GoatPrints",
        related_document_number=(supplier_receipt_number),
        invoice_number=(increase_invoice_number),
        article_name=article_name,
        quantity=str(increase_quantity),
    )

    warehouse_stock += increase_quantity

    warehouse_stock_display = (
        f"{warehouse_stock:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

    print("\n========== STANJE POSLE " "DOKUMENTA O POVEĆANJU ==========")

    print(f"\nDokument: " f"{increase_document['document_number']}")

    print(f"Povećanje: +" f"{increase_quantity}")

    print(f"Očekivana zaliha: " f"{warehouse_stock_display}")

    # =====================================================
    # PROVERA POSLE DOKUMENTA O POVEĆANJU
    # =====================================================

    page.get_by_text(
        "Šifarnici",
        exact=True,
    ).click()

    articles_link = page.get_by_role(
        "link",
        name="Artikli",
        exact=True,
    )

    expect(articles_link).to_be_visible(timeout=10000)

    articles_link.click()

    article_cell = page.get_by_role(
        "cell",
        name=article_name,
        exact=True,
    )

    expect(article_cell).to_be_visible(timeout=10000)

    article_cell.click()

    # =====================================================
    # ZALIHA
    # =====================================================

    supply_tab = page.get_by_test_id("iui-tab-supply")

    expect(supply_tab).to_be_visible(timeout=10000)

    supply_tab.click()

    warehouse_row = page.get_by_role("row").filter(has_text=warehouse_name)

    expect(warehouse_row).to_be_visible(timeout=10000)

    expect(
        warehouse_row.get_by_text(
            warehouse_stock_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print(
        f"\nASSERT OK - nakon Dokumenta "
        f"o povećanju stanje magacina je "
        f"{warehouse_stock_display}"
    )

    # =====================================================
    # ROBNA KARTICA
    # =====================================================

    stock_history_tab = page.get_by_test_id("iui-tab-stockHistory")

    expect(stock_history_tab).to_be_visible(timeout=10000)

    stock_history_tab.click()

    # =====================================================
    # ROBNA KARTICA - DOKUMENT O POVEĆANJU
    # =====================================================

    increase_quantity_display = (
        f"{increase_quantity:,.2f}".replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    increase_history_row = page.get_by_role("row").filter(
        has_text="Dokument o povećanju (Knjižno zaduženje)"
    )

    expect(increase_history_row).to_be_visible(timeout=10000)

    expect(
        increase_history_row.get_by_text(
            increase_quantity_display,
            exact=True,
        )
    ).to_be_visible(timeout=10000)

    print("\nASSERT OK - Dokument o povećanju " "postoji na Robnoj kartici.")

    print(f"Ulazna količina: " f"{increase_quantity_display}")

    print(
        f"\nASSERT OK - Dokument o povećanju "
        f"{increase_document['document_number']} "
        f"postoji na Robnoj kartici."
    )

    # =====================================================
    # VIŠAK
    # =====================================================

    surplus_quantity = random.randrange(
        1000,
        50001,
        1000,
    )

    surplus_internal_number = f"AUT-VIS-{unique_id}"

    visak.create_and_confirm(
        warehouse_name=warehouse_name,
        employee_name=employee_last_name,
        article_name=article_name,
        quantity=str(surplus_quantity),
        internal_number=surplus_internal_number,
    )

    warehouse_stock += surplus_quantity

    warehouse_stock_display = (
        f"{warehouse_stock:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    )

    print("\n========== STANJE POSLE VIŠKA ==========")

    print(f"Višak: +{surplus_quantity}")

    print(f"Stanje magacina: " f"{warehouse_stock_display}")
