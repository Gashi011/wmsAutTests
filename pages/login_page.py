import os
import re

from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        url = os.getenv("ERP_BASE_URL")

        if not url:
            raise ValueError(
                "ERP_BASE_URL nije definisan u .env fajlu."
            )

        self.page.goto(url)

    def login(
        self,
        username: str,
        password: str
    ):
        # =================================================
        # USERNAME
        # =================================================

        username_input = self.page.get_by_role(
            "textbox",
            name="Korisničko ime"
        )

        expect(
            username_input
        ).to_be_visible(timeout=15000)

        username_input.click()
        username_input.fill(username)

        expect(
            username_input
        ).to_have_value(username)

        # Ako postoji dugme Nastavi, koristi njega.
        # Ako ne postoji, koristi Enter.
        continue_button = self.page.get_by_role(
            "button",
            name="Nastavi"
        )

        if continue_button.count() > 0:
            expect(
                continue_button
            ).to_be_visible(timeout=5000)

            continue_button.click()
        else:
            username_input.press("Enter")

        # =================================================
        # PASSWORD
        # =================================================

        password_input = self.page.get_by_role(
            "textbox",
            name="Lozinka"
        )

        try:
            expect(
                password_input
            ).to_be_visible(timeout=10000)

        except AssertionError:
            # Ako prvi pokušaj nije prebacio formu,
            # ponovo pokušaj Enter na username polju.
            username_input.press("Enter")

            expect(
                password_input
            ).to_be_visible(timeout=10000)

        password_input.click()
        password_input.fill(password)

        # =================================================
        # LOGIN
        # =================================================

        login_button = self.page.get_by_role(
            "button",
            name="Prijavi se"
        )

        if login_button.count() > 0:
            expect(
                login_button
            ).to_be_visible(timeout=5000)

            login_button.click()
        else:
            password_input.press("Enter")

        # =================================================
        # POTVRDA DA JE LOGIN USPEO
        # =================================================

        expect(
            self.page
        ).not_to_have_url(
            re.compile(r"auth\.test\.inception\.rs"),
            timeout=20000
        )