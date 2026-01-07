// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Employee Gate Pass", {
	refresh(frm) {
        frm.set_df_property("out_datetime", "read_only", frm.is_new() ? 0 : 1)
        frm.set_df_property("in_datetime", "hidden", frm.is_new() ? 1 : 0)
        frm.set_df_property("actual_out_time", "hidden", frm.is_new() ? 1 : 0)
        frm.set_df_property("difference_hours", "hidden", frm.is_new() ? 1 : 0)
        if (!frm.is_new() && frm.doc.docstatus===0){
            frm.add_custom_button(__('Check In'), () =>
				frm.trigger("Check_In")
			).css({
                'background-color': '#000000','color': 'white',
            });
            frm.add_custom_button(__('Check Out'), () =>
				frm.trigger("Check_Out")
			).css({
                'background-color': '#000000','color': 'white',
            });
        }
	},
    employee(frm) {
        frappe.call({
            "method":"get_balance_hours",
            "doc": frm.doc,
            callback:function(r){
                if (r.message){
                    frm.set_value("balance_time", r.message)
                    frm.refresh_field("balance_time")
                }
            }
        })        
    },
    Check_In(frm){
        frappe.call({
            "method":"check_in",
            "doc": frm.doc,
            callback:function(r){
                if (r.message){
                    frm.reload_doc()
                }
            }
        })
    },
    Check_Out(frm){
        frappe.call({
            "method":"check_out",
            "doc": frm.doc,
            callback:function(r){
                if (r.message){
                    frm.reload_doc()
                }
            }
        })
    }
});