# Copyright 2026 Akretion (http://www.akretion.com).
# @author Florian Mounier <florian.mounier@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


from odoo import models


class ProductTemplateLink(models.Model):
    _inherit = "product.template.link"

    def get_product_variants(self):
        lefts = self.mapped("left_product_id")
        rights = self.mapped("right_product_id")
        return super().get_product_variants() | lefts | rights
