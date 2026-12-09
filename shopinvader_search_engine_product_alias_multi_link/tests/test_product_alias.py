# Copyright 2025 Akretion (http://www.akretion.com).
# @author Florian Mounier <florian.mounier@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.addons.shopinvader_search_engine_product_template_multi_link.tests.common import (  # noqa
    TestProductLinkBase,
)


class TestProductAliasLinkBase(TestProductLinkBase):
    def _create_links(self):
        self.template_4 = self.env.ref("product.product_product_4_product_template")
        self.template_4.product_template_link_ids.unlink()
        self.variant_4_1 = self.env.ref("product.product_product_4")  # steel, white
        self.variant_4_2 = self.env.ref("product.product_product_4b")  # steel, black
        self.variant_4_3 = self.env.ref(
            "product.product_product_4c"
        )  # aluminium, white
        # Deactivate the other variants to be sure they are not used in the tests
        (
            self.template_4.product_variant_ids
            - (self.variant_4_1 | self.variant_4_2 | self.variant_4_3)
        ).active = False
        self.attr_a = self.env.ref("product.product_attribute_value_2")  # aluminium
        self.attr_s = self.env.ref("product.product_attribute_value_1")  # steel
        self.attr_w = self.env.ref("product.product_attribute_value_3")  # white
        self.attr_b = self.env.ref("product.product_attribute_value_4")  # black

        self.variant_4_1_binding = self.variant_4_1._add_to_index(self.se_product_index)
        self.variant_4_2_binding = self.variant_4_2._add_to_index(self.se_product_index)
        self.variant_4_3_binding = self.variant_4_3._add_to_index(self.se_product_index)
        self.alias_4_1_3 = self.env["product.alias"].create(
            {
                "name": "Thelma white",
                "product_tmpl_id": self.template_4.id,
                "attribute_value_ids": [(6, 0, [self.attr_w[0].id])],
            }
        )
        self.alias_4_2 = self.env["product.alias"].create(
            {
                "name": "Thelma black",
                "product_tmpl_id": self.template_4.id,
                "attribute_value_ids": [(6, 0, [self.attr_b[0].id])],
            }
        )

        self.link_upselling_1_2 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_1.id,
                "left_product_id": self.variant_1_2.id,
                "right_product_tmpl_id": self.template_2.id,
                "type_id": self.up_selling_type.id,
            }
        )
        self.link_crosselling_1_3 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_4.id,
                "left_product_alias_id": self.alias_4_1_3.id,
                "right_product_tmpl_id": self.template_3.id,
                "right_product_id": self.variant_3_2.id,
                "type_id": self.cross_selling_type.id,
            }
        )
        self.link_crosselling_2_3 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_2.id,
                "left_product_id": self.variant_2_2.id,
                "right_product_tmpl_id": self.template_3.id,
                "right_product_id": self.variant_3_2.id,
                "type_id": self.cross_selling_type.id,
            }
        )
        self.link_one_way_3_2 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_4.id,
                "left_product_alias_id": self.alias_4_2.id,
                "right_product_tmpl_id": self.template_3.id,
                "type_id": self.link_type_asym.id,
            }
        )


class ProductAliasLinkCase(TestProductAliasLinkBase):
    def test_product_fallback_links_1_1(self):
        # 1st variant from template 1 gets nothing
        expected = {}
        self._assert_links(self.variant_1_1_binding, expected)

    def test_product_fallback_links_1_2(self):
        # 2nd variant gets links w/ template 2 main variant
        main2 = self.template_2.product_variant_ids.filtered(lambda x: x.main)
        expected = {
            "up_selling": [{"id": main2.id}],
        }
        self._assert_links(self.variant_1_2_binding, expected)

    def test_product_fallback_links_2_1(self):
        # and variant from template 2 gets links w/ variant 2 from template 1
        expected = {
            "up_selling": [{"id": self.variant_1_2.id}],
        }
        self._assert_links(self.variant_2_1_binding, expected)

    def test_product_fallback_links_2_2(self):
        expected = {
            "up_selling": [{"id": self.variant_1_2.id}],
            "cross_selling": [{"id": self.variant_3_2.id}],
        }
        self._assert_links(self.variant_2_2_binding, expected)

    def test_product_alias_links_4_1_3(self):
        # 2nd variant gets links w/ template 1 and 2 variants
        expected = {
            "cross_selling": [
                {"id": self.variant_3_2.id},
            ],
        }
        self._assert_links(self.variant_4_1_binding, expected)
        self._assert_links(self.variant_4_3_binding, expected)

    def test_product_alias_links_rev_1(self):
        # And the reverse
        expected = {
            "cross_selling": [
                {"id": self.variant_4_1.id},
                {"id": self.variant_2_2.id},
            ],
        }
        self._assert_links(self.variant_3_2_binding, expected)

    def test_product_alias_links_asym(self):
        # 1st variant from template 3 gets nothing
        expected = {}
        self._assert_links(self.variant_3_1_binding, expected)

    def test_product_alias_links_rev_asym(self):
        # 2nd variant from template 4 gets links w/ template 3 main variant from alias
        main3 = self.template_3.product_variant_ids.filtered(lambda x: x.main)
        expected = {
            "one_way": [{"id": main3.id}],
        }
        self._assert_links(self.variant_4_2_binding, expected)
