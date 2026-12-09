# Copyright 2025 Akretion (http://www.akretion.com).
# @author Florian Mounier <florian.mounier@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


from odoo.addons.shopinvader_search_engine_product_template_multi_link.tests.common import (  # noqa
    TestProductLinkBase,
)


class TestProductNoAliasLinkBase(TestProductLinkBase):
    def _create_links(self):
        self.template_4 = self.env.ref("product.product_product_4_product_template")
        self.template_4.product_template_link_ids.unlink()
        self.variant_4_1 = self.env.ref("product.product_product_4")  # steel, white
        self.variant_4_2 = self.env.ref("product.product_product_4b")  # steel, black
        self.variant_4_3 = self.env.ref(
            "product.product_product_4c"
        )  # aluminium, white
        self.attr_a = self.env.ref("product.product_attribute_value_2")  # aluminium
        self.attr_s = self.env.ref("product.product_attribute_value_1")  # steel
        self.attr_w = self.env.ref("product.product_attribute_value_3")  # white
        self.variant_4_1_binding = self.variant_4_1._add_to_index(self.se_product_index)
        self.variant_4_2_binding = self.variant_4_2._add_to_index(self.se_product_index)
        self.variant_4_3_binding = self.variant_4_3._add_to_index(self.se_product_index)
        self.alias_1 = self.env["product.alias"].create(
            {
                "name": "Alias for Thelma",
                "product_tmpl_id": self.template_4.id,
                "attribute_value_ids": [(6, 0, [self.attr_s[0].id])],
            }
        )

        self.link_upselling_1_2 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_1.id,
                "left_product_id": self.variant_1_2.id,
                "right_product_tmpl_id": self.template_2.id,
                "right_product_id": self.variant_2_2.id,
                "type_id": self.up_selling_type.id,
            }
        )
        self.link_crosselling_1_3 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_1.id,
                "left_product_id": self.variant_1_2.id,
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
        self.link_upselling_1_4a1 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_4.id,
                "left_product_id": self.variant_4_3.id,
                "right_product_tmpl_id": self.template_4.id,
                "right_product_alias_id": self.alias_1.id,
                "type_id": self.up_selling_type.id,
            }
        )
        self.link_one_way_3_2 = self.env["product.template.link"].create(
            {
                "left_product_tmpl_id": self.template_3.id,
                "left_product_id": self.variant_3_2.id,
                "right_product_tmpl_id": self.template_2.id,
                "right_product_id": self.variant_2_2.id,
                "type_id": self.link_type_asym.id,
            }
        )


class ProductNoAliasLinkCase(TestProductNoAliasLinkBase):
    # Check that everything still works without using aliases and empty variants

    def test_links_tmpl1(self):
        # 1st variant from template 1 gets nothing
        expected = {}
        self._assert_links(self.variant_1_1_binding, expected)
        # 2nd variant gets links w/ template 2 and 3 variants
        expected = {
            "up_selling": [{"id": self.variant_2_2.id}],
            "cross_selling": [{"id": self.variant_3_2.id}],
        }
        self._assert_links(self.variant_1_2_binding, expected)

    def test_links_tmpl2(self):
        # 1st variant from template 2 gets nothing
        expected = {}
        self._assert_links(self.variant_2_1_binding, expected)
        # 2nd variant gets links w/ template 2 and 3 variants
        expected = {
            "up_selling": [{"id": self.variant_1_2.id}],
            "cross_selling": [{"id": self.variant_3_2.id}],
        }
        self._assert_links(self.variant_2_2_binding, expected)

    def test_links_tmpl3(self):
        # 1st variant from template 3 gets nothing
        expected = {}
        self._assert_links(self.variant_3_1_binding, expected)
        # 2nd variant gets links w/ template 1 and 2 variants
        expected = {
            "cross_selling": [
                {"id": self.variant_1_2.id},
                {"id": self.variant_2_2.id},
            ],
            "one_way": [{"id": self.variant_2_2.id}],
        }
        self._assert_links(self.variant_3_2_binding, expected)
