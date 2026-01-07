// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Product Category Template', {
    refresh: function(frm) {
        frm.fields_dict['product_category_items'].grid.get_field('group').get_query = function(doc, cdt, cdn) {
            return {
                filters: {
                    'is_group': 1,
                    'disabled': 0
                }
            };
        };
        frm.fields_dict['product_category_items'].grid.get_field('sub_group').get_query = function(doc, cdt, cdn) {
            return {
                filters: {
                    'is_group': 0,
                    'disabled': 0
                }
            };
        };
    }
});

