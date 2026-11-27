import re

from playwright.sync_api import Page, expect


class Navigation:
    def __init__(self, page: Page):
        self.page = page

    def open_codebook(self, name: str):
        link = self.page.get_by_role(
            "link",
            name=name,
            exact=True
        )

        # Ako je meni Šifarnici zatvoren, otvori ga.
        if not link.is_visible():
            sifarnici = self.page.get_by_text(
                re.compile(r"^Šifarnici")
            )

            expect(sifarnici).to_be_visible(timeout=15000)
            sifarnici.click()

        expect(link).to_be_visible(timeout=15000)
        link.click()