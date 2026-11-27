import re

from playwright.sync_api import expect

from pages.navigation import Navigation


def test_login_and_open_artikli(authenticated_erp_page):
    page = authenticated_erp_page

    # Provera da više nismo na auth/login stranici
    expect(page).not_to_have_url(
        re.compile(r"auth\.test\.inception\.rs")
    )

    navigation = Navigation(page)

    navigation.open_artikli()

    # Osnovna provera da je sekcija Artikli dostupna
    expect(
        page.get_by_text("Artikli", exact=True).first
    ).to_be_visible()