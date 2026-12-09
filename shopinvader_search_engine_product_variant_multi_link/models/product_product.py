# Copyright (C) 2020 (http://www.camptocamp.com)
# @author Simone Orsi <simahawk@gmail.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from collections import defaultdict

from odoo import api, models

from odoo.addons.shopinvader_search_engine_product_template_multi_link.models.product_product import (  # noqa
    LinkPosition,
)


class ProductProduct(models.Model):
    _inherit = "product.product"

    @api.depends("product_variant_link_ids")
    def _compute_shopinvader_product_links(self):
        for record in self:
            links = self.product_variant_link_ids
            res = defaultdict(set)
            for link in links:
                position, target = self._get_target(link)
                if not target:
                    continue
                res[(position, link.type_id.id)].add(target.id)
            record.shopinvader_product_links = res

    def _get_target(self, link) -> tuple[LinkPosition, "ProductProduct"]:
        self.ensure_one()
        if link.left_product_id == self:
            position = LinkPosition.LEFT
            target = link.right_product_id
        else:
            position = LinkPosition.RIGHT
            target = link.left_product_id
        return position, target._filter_by_index()
