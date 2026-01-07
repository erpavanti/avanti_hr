// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Salary Slip", {
	refresh(frm) {
        update_dynamic_labels(frm);
        let flag = frappe.boot["Doctype~Hns Manual Payroll~Earning Deduction Base On Salary Structure"].toLowerCase();
        // console.log("Final Flag:", flag);
        // var grid = frm.fields_dict['items'].grid;

        if (flag && flag == 'true') 
        {
            // console.log("line 115");
            frm.set_df_property("pf", "hidden", 1);
            frm.set_df_property("esic", "hidden", 1);
            frm.set_df_property("ptax", "hidden", 1);
            
            frm.set_df_property("deductions", "hidden", 0);
            frm.set_df_property("earnings", "hidden", 0);
        } 
        else 
        {
            // console.log("line 123");
            frm.set_df_property("pf", "hidden", 0);
            frm.set_df_property("esic", "hidden", 0);
            frm.set_df_property("ptax", "hidden", 0);
            
            frm.set_df_property("earnings", "hidden", 1);
            frm.set_df_property("deductions", "hidden", 1);
        }
	},
    onload_post_render: function (frm) 
    {
        update_dynamic_labels(frm);
    },
    onload: function (frm) 
    {
        update_dynamic_labels(frm);
    },
});
function update_dynamic_labels(frm) {
    frappe.db.get_list("Salary Component", {
        filters: {
            custom_manual_payroll_field: ["!=", ""]
        },
        fields: ["name", "custom_manual_payroll_field"]
    }).then(salary_components => {

        const fieldname_map = {
            "TDS": "tds",
            "Additional 1": "additional_amt",
            "Additional 2": "additional_amt_2",
            "Additional 3": "additional_amt_3",
            "Additional 4": "additional_amt_4",
            "Additional 5": "additional_amt_5",
            "Deduction 1": "deduction_amt",
            "Deduction 2": "deduction_amt_2",
            "Deduction 3": "deduction_amt_3",
            "Deduction 4": "deduction_amt_4",
            "Deduction 5": "deduction_amt_5"
        };

        salary_components.forEach(component => {
            const fieldname = fieldname_map[component.custom_manual_payroll_field];
            if (!fieldname) return;

            const df = frappe.meta.get_docfield(frm.doc.doctype, fieldname, frm.doc.name);
            if (df) {
                df.label = component.name;
            }

            frm.set_df_property(fieldname, "label", component.name);
            frm.refresh_field(fieldname);
        });
    });
}
