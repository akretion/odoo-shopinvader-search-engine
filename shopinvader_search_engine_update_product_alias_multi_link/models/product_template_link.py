# Copyright 2026 Akretion (http://www.akretion.com).
# @author Florian Mounier <florian.mounier@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


from odoo import models


class ProductTemplateLink(models.Model):
    _inherit = "product.template.link"

    def get_product_variants(self):
        lefts = self.mapped("left_product_alias_id").mapped(
            lambda alias: alias.product_tmpl_id.product_variant_ids.filtered(
                lambda v: v.alias_id == alias
            )
        )
        rights = self.mapped("right_product_alias_id").mapped(
            lambda alias: alias.product_tmpl_id.product_variant_ids.filtered(
                lambda v: v.alias_id == alias
            )
        )
        return super().get_product_variants() | lefts | rights
