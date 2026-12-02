import time

from pages.codebooks.cost_centers_page import CostCentersPage


def test_create_cost_center(authenticated_erp_page):
    page = authenticated_erp_page

    unique_id = str(int(time.time()))

    cost_center_name = f"AUT-MTT-{unique_id}"

    cost_center_code = unique_id

    cost_centers = CostCentersPage(page)

    cost_centers.create_cost_center(
        naziv=cost_center_name,
        sifra=cost_center_code,
    )
