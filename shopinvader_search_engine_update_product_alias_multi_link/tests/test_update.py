# Copyright 2026 Akretion (http://www.akretion.com).
# @author Florian Mounier <florian.mounier@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.addons.shopinvader_search_engine_update.tests.common import (
    TestProductBindingUpdateBase,
)


class TestUpdate(TestProductBindingUpdateBase):
    def setup_records(self, backend=None):
        self.env = self.env(
            context=dict(
                self.env.context,
                _product_variant_link_bypass_check=True,
            )
        )
        rv = super().setup_records(backend=backend)
        self.product_template = self.product.product_tmpl_id
        self.product_template_2 = self.env["product.template"].create({"name": "P2"})
        self.product_2 = self.product_template_2.product_variant_id

        self.product_template_3 = self.env["product.template"].create({"name": "P3"})
        self.product_3 = self.product_template_3.product_variant_id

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
                "name": "Alias for Thelma Steel",
                "product_tmpl_id": self.template_4.id,
                "attribute_value_ids": [(6, 0, [self.attr_s[0].id])],
            }
        )
        self.variant_4_3_binding = self.variant_4_3._add_to_index(self.se_product_index)
        xmlid = "product_template_multi_link.product_template_link_type_up_selling"
        self.link_type_up_sell = self.env.ref(xmlid)
        self.model = self.env["product.template.link"]

        self.product_binding_2 = self.product_2._add_to_index(self.se_product_index)
        self.product_binding_3 = self.product_3._add_to_index(self.se_product_index)
        self.variant_4_1_binding = self.variant_4_1._add_to_index(self.se_product_index)
        self.variant_4_2_binding = self.variant_4_2._add_to_index(self.se_product_index)
        self.variant_4_3_binding = self.variant_4_3._add_to_index(self.se_product_index)
        self.product_bindings = (
            self.product_binding
            + self.product_binding_2
            + self.product_binding_3
            + self.variant_4_1_binding
            + self.variant_4_2_binding
            + self.variant_4_3_binding
        )
        self.product_bindings.write({"state": "done"})
        return rv

    def test_flow(self):
        # given
        vals = {
            # In theory left/right_product_tmpl_id should be the templates of
            # left/right_product(_alias)_id but it should update in all cases
            "left_product_tmpl_id": self.env["product.template"]
            .create({"name": "P4"})
            .id,
            "right_product_tmpl_id": self.env["product.template"]
            .create({"name": "P5"})
            .id,
            "left_product_id": self.variant_4_3.id,
            "right_product_alias_id": self.alias_1.id,
            "type_id": self.link_type_up_sell.id,
        }
        # when
        link = self.model.create(vals)
        # then
        self.assertEqual(self.product_binding.state, "done")
        self.assertEqual(self.product_binding_2.state, "done")
        self.assertEqual(self.product_binding_3.state, "done")
        self.assertEqual(self.variant_4_1_binding.state, "to_recompute")
        self.assertEqual(self.variant_4_2_binding.state, "to_recompute")
        self.assertEqual(self.variant_4_3_binding.state, "to_recompute")

        # given
        self.product_bindings.write({"state": "done"})
        # when
        link.left_product_id = self.product
        # then
        self.assertEqual(self.product_binding.state, "to_recompute")
        self.assertEqual(self.product_binding_2.state, "done")
        self.assertEqual(self.product_binding_3.state, "done")
        self.assertEqual(self.variant_4_1_binding.state, "to_recompute")
        self.assertEqual(self.variant_4_2_binding.state, "to_recompute")
        self.assertEqual(self.variant_4_3_binding.state, "to_recompute")

        # given
        self.product_bindings.write({"state": "done"})
        # when
        link.right_product_alias_id = None
        link.right_product_id = self.product_2
        # then
        self.assertEqual(self.product_binding.state, "to_recompute")
        self.assertEqual(self.product_binding_2.state, "to_recompute")
        self.assertEqual(self.product_binding_3.state, "done")
        self.assertEqual(self.variant_4_1_binding.state, "to_recompute")
        self.assertEqual(self.variant_4_2_binding.state, "to_recompute")
        self.assertEqual(self.variant_4_3_binding.state, "done")

        # given
        self.product_bindings.write({"state": "done"})
        # when
        link.unlink()
        # then
        self.assertEqual(self.product_binding.state, "to_recompute")
        self.assertEqual(self.product_binding_2.state, "to_recompute")
        self.assertEqual(self.product_binding_3.state, "done")
        self.assertEqual(self.variant_4_1_binding.state, "done")
        self.assertEqual(self.variant_4_2_binding.state, "done")
        self.assertEqual(self.variant_4_3_binding.state, "done")
