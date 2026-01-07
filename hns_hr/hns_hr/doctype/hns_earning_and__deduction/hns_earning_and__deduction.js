// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Earning and  Deduction", {
    onload(frm) {
		frm.trigger("set_default_company");
	},

	set_default_company(frm) {
		if (!frm.doc.company) {
			frm.set_value("company", frappe.defaults.get_default("company"));
		}
	},
	refresh(frm) {
        set_month_from_date(frm);
        frm.set_query("employee",function(){
            return{
                filters:{
                    "status":"Active",
                }
            }
        });
	},
    date: function(frm) 
    {
        set_month_from_date(frm);
    },
});
function set_month_from_date(frm) {
	if (frm.doc.date) {
		let date = frappe.datetime.str_to_obj(frm.doc.date);
		let month_number = ("0" + (date.getMonth() + 1)).slice(-2);
		frm.set_value('month', month_number);
	} else {
		frm.set_value('month', "");
	}
}