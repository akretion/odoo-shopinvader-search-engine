# Copyright 2021 Camptocamp SA
# @author Iván Todorovich <ivan.todorovich@gmail.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from unittest import mock

from odoo import Command

from odoo.addons.shopinvader_search_engine.tests.common import TestBindingIndexBase


class TestProductBinding(TestBindingIndexBase):
    def setup_records(self, backend=None):
        rv = super().setup_records(backend=backend)
        self.index = self.env["se.index"].create(
            {
                "name": "product",
                "backend_id": self.backend.id,
                "model_id": self.env.ref("product.model_product_product").id,
                "serializer_type": "shopinvader_product_exports",
            }
        )
        self.product = self.env.ref("product.product_product_4b")
        self.base_pricelist = self.env["product.pricelist"].create(
            {
                "name": "Test pricelist",
            }
        )
        self.business_pricelist = self.env.ref("product_get_price_helper.pricelist_1")
        self.tax_inc = self.env["account.tax"].create(
            {
                "name": "Tax inc",
                "amount": 15.0,
                "amount_type": "percent",
                "price_include_override": "tax_included",
                "type_tax_use": "sale",
            }
        )
        self.tax_exc = self.env["account.tax"].create(
            {
                "name": "Tax exc",
                "amount": 15.0,
                "amount_type": "percent",
                "type_tax_use": "sale",
            }
        )
        self.fpos_fr = self.env["account.fiscal.position"].create(
            {
                "name": "Default",
                "auto_apply": True,
                "country_id": self.env.ref("base.fr").id,
            }
        )
        self.fpos_fr_vat = self.env["account.fiscal.position"].create(
            {
                "name": "Default",
                "auto_apply": True,
                "vat_required": True,
                "country_id": self.env.ref("base.fr").id,
                "tax_ids": [
                    Command.create(
                        {
                            "tax_src_id": self.tax_inc.id,
                            "tax_dest_id": self.tax_exc.id,
                        }
                    )
                ],
            }
        )

        self.product.product_tmpl_id.taxes_id = self.tax_inc
        self.product_binding = self.product._add_to_index(self.index)
        return rv

    def test_binding_price_incl(self):
        self.product_binding.recompute_json()
        data = self.product_binding.data

        self.assertEqual(
            data["price"],
            {
                "value": 750.0,
                "tax_included": True,
                "discount": 0.0,
                "original_value": 750.0,
                "value_taxed": 750.0,
                "value_untaxed": 652.17,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )

    def test_binding_price_excl(self):
        self.product.product_tmpl_id.taxes_id = self.tax_exc
        self.product_binding.recompute_json()
        data = self.product_binding.data

        self.assertEqual(
            data["price"],
            {
                "value": 750.0,
                "tax_included": False,
                "discount": 0.0,
                "original_value": 750.0,
                "value_taxed": 862.5,
                "value_untaxed": 750.0,
                "original_value_taxed": 862.5,
                "original_value_untaxed": 750.0,
            },
        )

    def test_product_get_price(self):
        # self.base_pricelist doesn't define a tax mapping. We are tax included
        fiscal_position_fr = self.fpos_fr
        price = self.product._get_price(
            pricelist=self.base_pricelist, fposition=fiscal_position_fr
        )
        self.assertEqual(
            price,
            {
                "value": 750.0,
                "tax_included": True,
                "discount": 0.0,
                "original_value": 750.0,
                "value_taxed": 750.0,
                "value_untaxed": 652.17,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )
        # promotion price list define a discount of 20% on all product
        promotion_price_list = self.business_pricelist
        price = self.product._get_price(
            pricelist=promotion_price_list, fposition=fiscal_position_fr
        )
        self.assertEqual(
            price,
            {
                "value": 600.0,
                "tax_included": True,
                "discount": 0.0,
                "original_value": 600.0,
                "value_taxed": 600.0,
                "value_untaxed": 521.74,
                "original_value_taxed": 600.0,
                "original_value_untaxed": 521.74,
            },
        )
        # use a fiscal position defining a mapping from tax included to tax
        # excluded
        tax_exclude_fiscal_position = self.fpos_fr_vat
        price = self.product._get_price(
            pricelist=self.base_pricelist, fposition=tax_exclude_fiscal_position
        )
        self.assertEqual(
            price,
            {
                "value": 652.17,
                "tax_included": False,
                "discount": 0.0,
                "original_value": 652.17,
                "value_taxed": 750.0,
                "value_untaxed": 652.17,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )
        price = self.product._get_price(
            pricelist=promotion_price_list, fposition=tax_exclude_fiscal_position
        )
        self.assertEqual(
            price,
            {
                "value": 521.74,
                "tax_included": False,
                "discount": 0.0,
                "original_value": 521.74,
                "value_taxed": 600.0,
                "value_untaxed": 521.74,
                "original_value_taxed": 600.0,
                "original_value_untaxed": 521.74,
            },
        )

    def test_product_get_price_per_qty(self):
        # Define a promotion price for the product with min_qty = 10
        fposition = self.fpos_fr
        pricelist = self.base_pricelist
        self.env["product.pricelist.item"].create(
            {
                "name": "Discount on Product when Qty >= 10",
                "pricelist_id": pricelist.id,
                "base": "list_price",
                "compute_price": "percentage",
                "percent_price": "20",
                "applied_on": "0_product_variant",
                "product_id": self.product.id,
                "min_quantity": 10.0,
            }
        )
        # Case 1 (qty = 1.0). No discount is applied
        price = self.product._get_price(
            qty=1.0, pricelist=pricelist, fposition=fposition
        )
        self.assertEqual(
            price,
            {
                "value": 750.0,
                "tax_included": True,
                "discount": 0.0,
                "original_value": 750.0,
                "value_taxed": 750.0,
                "value_untaxed": 652.17,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )
        # Case 2 (qty = 10.0). Discount is applied
        # promotion price list define a discount of 20% on all product
        price = self.product._get_price(
            qty=10.0, pricelist=pricelist, fposition=fposition
        )
        self.assertEqual(
            price,
            {
                "value": 600.0,
                "tax_included": True,
                "discount": 0.0,
                "original_value": 600.0,
                "value_taxed": 600.0,
                "value_untaxed": 521.74,
                "original_value_taxed": 600.0,
                "original_value_untaxed": 521.74,
            },
        )

    @mock.patch(
        "odoo.addons.product.models.product_pricelist_item.PricelistItem._show_discount"
    )
    def test_product_get_price_discount_policy(self, show_discount):
        # Ensure that discount is with 2 digits
        self.env.ref("product.decimal_discount").digits = 2
        # self.base_pricelist doesn't define a tax mapping. We are tax included
        # we modify the discount_policy
        self.product.taxes_id.price_include = True
        show_discount.return_value = False
        fiscal_position_fr = self.fpos_fr
        price = self.product._get_price(
            pricelist=self.base_pricelist, fposition=fiscal_position_fr
        )
        self.assertEqual(
            price,
            {
                "value": 750.0,
                "tax_included": True,
                "discount": 0.0,
                "original_value": 750.0,
                "value_taxed": 750.0,
                "value_untaxed": 652.17,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )
        # promotion price list define a discount of 20% on all product
        # we modify the discount_policy
        show_discount.return_value = True
        promotion_price_list = self.business_pricelist
        price = self.product._get_price(
            pricelist=promotion_price_list, fposition=fiscal_position_fr
        )
        self.assertEqual(
            price,
            {
                "value": 600.0,
                "tax_included": True,
                "discount": 20.0,
                "original_value": 750.0,
                "value_taxed": 600.0,
                "value_untaxed": 521.74,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )
        # use the fiscal position defining a mapping from tax included to tax
        # excluded
        # Tax mapping should not impact the computation of the discount and
        # the original value
        tax_exclude_fiscal_position = self.fpos_fr_vat
        show_discount.return_value = False
        price = self.product._get_price(
            pricelist=self.base_pricelist, fposition=tax_exclude_fiscal_position
        )
        self.assertEqual(
            price,
            {
                "value": 652.17,
                "tax_included": False,
                "discount": 0.0,
                "original_value": 652.17,
                "value_taxed": 750.0,
                "value_untaxed": 652.17,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )
        show_discount.return_value = True
        price = self.product._get_price(
            pricelist=promotion_price_list, fposition=tax_exclude_fiscal_position
        )
        self.assertEqual(
            price,
            {
                "value": 521.74,
                "tax_included": False,
                "discount": 20.0,
                "original_value": 652.17,
                "value_taxed": 600.0,
                "value_untaxed": 521.74,
                "original_value_taxed": 750.0,
                "original_value_untaxed": 652.17,
            },
        )
