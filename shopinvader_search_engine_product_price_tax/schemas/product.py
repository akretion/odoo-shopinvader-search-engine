# Copyright 2026 Akretion (http://www.akretion.com).
# @author Florian Mounier <florian.mounier@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.addons.shopinvader_search_engine_product_price.schemas import (
    ProductPriceInfo as ProductPriceInfoBase,
)


class ProductPriceInfo(ProductPriceInfoBase, extends=True):
    value_taxed: float = 0
    value_untaxed: float = 0
    original_value_taxed: float = 0
    original_value_untaxed: float = 0
