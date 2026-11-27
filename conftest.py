import os
import re

import pytest
from dotenv import load_dotenv
from playwright.sync_api import expect

from pages.login_page import LoginPage

load_dotenv()


@pytest.fixture
def authenticated_erp_page(browser):
    username = os.getenv("ERP_USERNAME")
    password = os.getenv("ERP_PASSWORD")

    if not username:
        raise ValueError("ERP_USERNAME nije definisan u .env fajlu.")

    if not password:
        raise ValueError("ERP_PASSWORD nije definisan u .env fajlu.")

    context = browser.new_context()
    page = context.new_page()

    login_page = LoginPage(page)

    login_page.open()

    login_page.login(
        username=username,
        password=password,
    )

    # =====================================================
    # PROVERA DA LI JE LOGIN USPEŠAN
    # =====================================================

    try:
        expect(
            page.get_by_text(
                "Algoritam doo",
                exact=True,
            ).first
        ).to_be_visible(timeout=10000)

    except AssertionError:
        current_url = page.url

        context.close()

        raise RuntimeError(
            "\nLOGIN NIJE USPEŠAN.\n"
            "Korisnik nije ulogovan u Algoritam doo.\n"
            f"Trenutni URL: {current_url}\n"
            "Test je prekinut."
        )

    print(
        "\n========================================"
        "\nLOGIN OK - Algoritam doo"
        "\n========================================"
    )

    yield page

    context.close()
