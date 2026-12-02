import random
import re
import time

import pytest
from playwright.sync_api import expect

from pages.codebooks.zaposleni_page import ZaposleniPage
from pages.codebooks.magacini_page import MagaciniPage
from pages.codebooks.artikli_page import ArtikliPage
from pages.codebooks.cost_centers_page import CostCentersPage
from pages.codebooks.cost_holders_page import CostHoldersPage
from pages.documents.pocetno_stanje_page import PocetnoStanjePage
from pages.documents.manjak_page import ManjakPage


def format_quantity(quantity: int) -> str:
    return f"{quantity:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _assert_stock(page, artikli, article_name, holder_name, quantity):
    artikli.open_article(article_name)
    tab = page.get_by_test_id("iui-tab-supply")
    expect(tab).to_be_visible(timeout=10000)
    tab.click()
    table = page.get_by_role("table").filter(
        has=page.get_by_role("columnheader", name="Stanje po nosiocu zaliha", exact=True)
    )
    holder_row = table.get_by_role("row").filter(has_text=holder_name)
    total_row = table.get_by_role("row").filter(has_text="Ukupno za sve")
    expected = format_quantity(quantity)
    for row in (holder_row, total_row):
        expect(row).to_have_count(1, timeout=10000)
        expect(row.get_by_role("cell").last).to_have_text(expected, timeout=10000)
    print(f"\nASSERT OK - {holder_name}: {expected}\nASSERT OK - ukupno: {expected}")


def _assert_stock_history(page, holder_name, initial, shortage):
    tab = page.get_by_test_id("iui-tab-stockHistory")
    expect(tab).to_be_visible(timeout=10000)
    tab.click()
    table = page.get_by_role("table").filter(
        has=page.get_by_role("columnheader", name="Broj dokumenta", exact=True)
    )
    expect(table).to_be_visible(timeout=10000)
    # Svaki scenario ima zaseban artikal i tačno jedan Manjak.
    group = table.get_by_role("row").filter(has_text=holder_name)
    expect(group.first).to_be_visible(timeout=10000)
    initial_row = table.get_by_role("row").filter(
        has=page.get_by_role("cell", name="Početno stanje", exact=True)
    )
    shortage_row = table.get_by_role("row").filter(
        has=page.get_by_role("cell", name="Manjak", exact=True)
    )
    expect(initial_row).to_have_count(1, timeout=10000)
    expect(shortage_row).to_have_count(1, timeout=10000)

    # Koristimo accessible name zaglavlja umesto sirovog inner_text(),
    # koji može sadržati dodatni tekst ikonica ili kontrola sortiranja.
    headers = table.get_by_role("columnheader")
    print(f"\nRobna kartica - zaglavlja: {headers.all_inner_texts()!r}")

    def column_index(name: str) -> int:
        header = table.get_by_role(
            "columnheader",
            name=re.compile(rf"\b{re.escape(name)}\b", re.IGNORECASE),
        )
        expect(header).to_have_count(1, timeout=10000)
        expect(header).to_be_visible(timeout=10000)
        index = header.evaluate(
            "(el) => el.cellIndex ?? Array.from(el.parentElement.children).indexOf(el)"
        )
        assert index >= 0, f"Nije pronađena pozicija kolone: {name}"
        print(f"Robna kartica - {name}: indeks {index}")
        return index

    incoming, outgoing, balance, number = (
        column_index(name) for name in ("Ulaz", "Izlaz", "Saldo", "Broj dokumenta")
    )
    assert len({incoming, outgoing, balance, number}) == 4, (
        "Kolone Robne kartice nemaju različite indekse."
    )
    expected_balance = initial - shortage
    for row, values in (
        (initial_row, (initial, 0, initial)),
        (shortage_row, (0, shortage, expected_balance)),
    ):
        cells = row.get_by_role("cell")
        for index, value in zip((incoming, outgoing, balance), values):
            expect(cells.nth(index)).to_have_text(format_quantity(value), timeout=10000)

    number_cell = shortage_row.get_by_role("cell").nth(number)
    expect(number_cell).to_have_text(re.compile(r"^[A-ZČĆŠĐŽ0-9]+-\d+/\d{4}$"), timeout=10000)
    print(f"\nASSERT OK - Robna kartica: {number_cell.inner_text()}"
          f"\nUlaz: 0,00\nIzlaz: {format_quantity(shortage)}"
          f"\nSaldo: {format_quantity(expected_balance)}")


@pytest.mark.parametrize(
    "holder_type",
    ["Magacin", "Mesto troška", "Nosilac troškova"],
    ids=["magacin", "mesto_troska", "nosilac_troskova"],
)
def test_manjak(authenticated_erp_page, holder_type):
    page = authenticated_erp_page
    unique_id = str(int(time.time()))
    employee_last_name = f"AUT-ZAP-{unique_id}"
    employee_name = f"AUT Test {employee_last_name}"
    employee_option = f"{unique_id} - {employee_name}"
    warehouse_name = f"AUT-MAG-{unique_id}"
    article_name = f"AUT-ART-{unique_id}"

    initial = random.randrange(150000, 300001, 1000)
    shortage = random.randrange(1000, 50001, 1000)
    expected_balance = initial - shortage
    assert 0 < shortage < initial
    print(f"\n========== MANJAK - {holder_type} =========="
          f"\nPočetno stanje: {initial}\nManjak: {shortage}"
          f"\nOčekivano stanje: {expected_balance}")

    zaposleni = ZaposleniPage(page)
    magacini = MagaciniPage(page)
    artikli = ArtikliPage(page)
    pocetno_stanje = PocetnoStanjePage(page)
    manjak = ManjakPage(page)

    # 1. Zaposleni i osnovni magacin za šifriranje artikla.
    zaposleni.create_employee(ime="AUT Test", prezime=employee_last_name,
                              evidencioni_broj=unique_id)
    warehouse_display = magacini.create_warehouse(
        sifra=unique_id, naziv=warehouse_name, magacioner_option=employee_option,
        ulica=f"Ulica {unique_id}", grad=f"Grad {unique_id}",
    )

    # 2. Nosilac zaliha na kojem će biti Početno stanje i Manjak.
    if holder_type == "Magacin":
        holder_name = warehouse_name
    elif holder_type == "Mesto troška":
        holder_name = f"AUT-MTT-{unique_id}"
        CostCentersPage(page).create_cost_center(naziv=holder_name, sifra=unique_id)
    else:
        holder_name = f"AUT-CDHLD-{unique_id}"
        CostHoldersPage(page).create_cost_holder(naziv=holder_name, sifra=unique_id)

    # 3. Artikal i početna zaliha na izabranom nosiocu.
    artikli.create_article(sifra=unique_id, naziv=article_name, magacin=warehouse_display)
    pocetno_stanje.create_and_confirm(
        warehouse_name=holder_name, employee_name=employee_name,
        article_name=article_name, quantity=str(initial), holder_type=holder_type,
    )
    _assert_stock(page, artikli, article_name, holder_name, initial)

    # 4. Manjak: zaglavlje, negativna provera bez stavki, stavka, potvrda.
    manjak.create_draft(holder_type=holder_type, holder_name=holder_name,
                        employee_name=employee_name, note=f"AUT Manjak {unique_id} - {holder_type}")
    manjak.assert_cannot_confirm_without_items()
    manjak.add_item(article_name=article_name, quantity=shortage)
    manjak.confirm()

    # 5. Provera umanjenja zaliha i izlaznog prometa.
    _assert_stock(page, artikli, article_name, holder_name, expected_balance)
    _assert_stock_history(page, holder_name, initial, shortage)
    print(f"\n========== MANJAK - {holder_type}: ASSERT OK ==========")
