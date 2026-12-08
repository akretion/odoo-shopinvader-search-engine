# Copyright (C) 2018 - Today: GRAP (http://www.grap.coop)
# @author: Sylvain LE GAL (https://twitter.com/legalsylvain)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from .common import TestProductLinkBase


class TestProductLinkCase(TestProductLinkBase):
    def _assert_links(self, binding, expected):
        binding.with_context(index=self.se_product_index).recompute_json()
        self.assertEqual(binding.data["links"], expected)

    def test_links(self):
        # the result is the same for each product and it matches the main variant only
        main1 = self.template_1.product_variant_ids.filtered(lambda x: x.main)
        main2 = self.template_2.product_variant_ids.filtered(lambda x: x.main)
        main3 = self.template_3.product_variant_ids.filtered(lambda x: x.main)

        expected = {
            "up_selling": [{"id": main2.id}],
            "cross_selling": [{"id": main3.id}],
        }
        self._assert_links(self.variant_1_1_binding, expected)
        self._assert_links(self.variant_1_2_binding, expected)

        expected = {
            "cross_selling": [{"id": main3.id}],
            "up_selling": [{"id": main1.id}],
        }
        self._assert_links(self.variant_2_1_binding, expected)
        self._assert_links(self.variant_2_2_binding, expected)

        expected = {
            "cross_selling": [
                {"id": main1.id},
                {"id": main2.id},
            ],
        }
        expected["one_way"] = [{"id": main2.id}]
        self._assert_links(self.variant_3_1_binding, expected)
        self._assert_links(self.variant_3_2_binding, expected)

    def test_links_ordered_by_sequence(self):
        """The links must be exported in the order of the product links.

        The order is the one of the links (sequence), not the one of the ids.
        """
        # create 3 products, the smallest id gets the biggest sequence so that
        # the expected order is the reverse of the ids order
        variants_by_sequence = {}
        for sequence in (31, 21, 11):
            template = self.env["product.template"].create(
                {"name": f"Link sequence {sequence}"}
            )
            self.env["product.template.link"].create(
                {
                    "left_product_tmpl_id": self.template_1.id,
                    "right_product_tmpl_id": template.id,
                    "type_id": self.cross_selling_type.id,
                    "sequence": sequence,
                }
            )
            variant = template.product_variant_id
            variant._add_to_index(self.se_product_index)
            variants_by_sequence[sequence] = variant

        main3 = self.template_3.product_variant_ids.filtered(lambda x: x.main)
        # the existing link to template_3 has the default sequence (10)
        expected_ids = [main3.id] + [
            variants_by_sequence[sequence].id for sequence in (11, 21, 31)
        ]
        binding = self.variant_1_1_binding.with_context(index=self.se_product_index)
        binding.recompute_json()
        self.assertEqual(
            [link["id"] for link in binding.data["links"]["cross_selling"]],
            expected_ids,
        )
