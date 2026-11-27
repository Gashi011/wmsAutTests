import random
import time

from pages.codebooks.zaposleni_page import ZaposleniPage
from pages.codebooks.magacini_page import MagaciniPage
from pages.codebooks.artikli_page import ArtikliPage

from pages.documents.pocetno_stanje_page import PocetnoStanjePage
from pages.documents.prenosnica_page import PrenosnicaPage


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


def format_quantity(value: int):
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def test_prenosnica_magacin_magacin(
    authenticated_erp_page,
):
    page = authenticated_erp_page

    # ostatak testa...
