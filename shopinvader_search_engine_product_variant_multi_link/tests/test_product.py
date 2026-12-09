# Copyright (C) 2020 (http://www.camptocamp.com)
# @author Simone Orsi <simahawk@gmail.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.addons.shopinvader_search_engine_product_template_multi_link.tests.common import (  # noqa
    TestProductLinkBase,
)


class TestProductVariantLinkBase(TestProductLinkBase):
    def _create_links(self):
        rv = super()._create_links()
        # set non main variants in the links
        self.link_upselling_1_2.write(
            {
                "left_product_id": self.variant_1_2.id,
                "right_product_id": self.variant_2_2.id,
            }
        )
        self.link_crosselling_1_3.write(
            {
                "left_product_id": self.variant_1_2.id,
                "right_product_id": self.variant_3_2.id,
            }
        )
        self.link_crosselling_2_3.write(
            {
                "left_product_id": self.variant_2_2.id,
                "right_product_id": self.variant_3_2.id,
            }
        )
        self.link_one_way_3_2.write(
            {
                "left_product_id": self.variant_3_2.id,
                "right_product_id": self.variant_2_2.id,
            }
        )
        return rv


class TestProductLinkCase(TestProductVariantLinkBase):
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
