# Copyright 2025 Akretion (http://www.akretion.com).
# @author Florian Mounier <florian.mounier@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from collections import defaultdict

from odoo import api, models
from odoo.fields import first

from odoo.addons.product.models.product_template import ProductTemplate
from odoo.addons.product_alias.models.product_alias import ProductAlias
from odoo.addons.shopinvader_search_engine_product_template_multi_link.models.product_product import (  # noqa
    LinkPosition,
)


class ProductProduct(models.Model):
    _inherit = "product.product"

    @api.depends("product_tmpl_id.product_template_link_ids")
    def _compute_shopinvader_product_links(self):
        for record in self:
            # Consider all links where the product is involved,
            # non matching (alias / variant filtered) will be removed when looking
            # for the target
            links = self.product_template_link_ids
            res = defaultdict(set)
            for link in links:
                position, target = self._get_target(link)
                if not target:
                    continue
                res[(position, link.type_id.id)].add(target.id)
            record.shopinvader_product_links = res

    def _get_target(self, link) -> tuple[LinkPosition, "ProductProduct"]:
        # Determine the target product (variant, alias or template) depending
        # on the specificity of the link for both sides
        right_target = (
            link.right_product_id
            or link.right_product_alias_id
            or link.right_product_tmpl_id
        )
        left_target = (
            link.left_product_id
            or link.left_product_alias_id
            or link.left_product_tmpl_id
        )

        # Check from most specific to least specific
        # Variant match
        if link.left_product_id == self:
            return LinkPosition.LEFT, self._get_matching_product_bound(right_target)
        if link.right_product_id == self:
            return LinkPosition.RIGHT, self._get_matching_product_bound(left_target)

        # Alias match
        if self.alias_id:
            if not link.left_product_id and link.left_product_alias_id == self.alias_id:
                return (
                    LinkPosition.LEFT,
                    self._get_matching_product_bound(right_target),
                )
            if (
                not link.right_product_id
                and link.right_product_alias_id == self.alias_id
            ):
                return (
                    LinkPosition.RIGHT,
                    self._get_matching_product_bound(left_target),
                )

        # Template match
        if (
            not link.left_product_id
            and not link.left_product_alias_id
            and link.left_product_tmpl_id == self.product_tmpl_id
        ):
            return LinkPosition.LEFT, self._get_matching_product_bound(right_target)
        if (
            not link.right_product_id
            and not link.right_product_alias_id
            and link.right_product_tmpl_id == self.product_tmpl_id
        ):
            return LinkPosition.RIGHT, self._get_matching_product_bound(left_target)

        return LinkPosition.LEFT, self.env["product.product"].browse()

    def _get_matching_product_bound(
        self,
        product_or_alias_or_variant: "ProductProduct | ProductAlias| ProductTemplate",
    ):
        if isinstance(product_or_alias_or_variant, ProductProduct):
            return product_or_alias_or_variant._filter_by_index()

        if isinstance(product_or_alias_or_variant, ProductTemplate):
            return self._get_main_product_bound(
                product_or_alias_or_variant.product_variant_ids
            )

        if isinstance(product_or_alias_or_variant, ProductAlias):
            return first(
                product_or_alias_or_variant.product_tmpl_id.product_variant_ids.filtered(
                    lambda v: v.alias_id == product_or_alias_or_variant
                )._filter_by_index()
            )

        raise TypeError(f"Unexpected product type: {type(product_or_alias_or_variant)}")
