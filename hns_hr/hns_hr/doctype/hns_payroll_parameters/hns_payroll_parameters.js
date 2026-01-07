// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Payroll Parameters", {
	refresh: function(frm,cdt,cdn) {
        let child = locals[cdt][cdn]
        if(frm.is_new()){
            year_start_date = erpnext.utils.get_fiscal_year(frappe.datetime.get_today(), true)[1],
            frm.set_value("start_date", year_start_date)
            frm.refresh_field("start_date")
        }
        var attendance_status_string = frappe.boot['Doctype~Hns Payroll Parameters~attendance_status'];
        if(attendance_status_string){
            let options_list = attendance_status_string.split(",").map(attendance_status_string => attendance_status_string.trim());
            frm.set_df_property('details', 'options', options_list, frm.docname, 'attendance_status', child.name)
            frm.fields_dict['details'].grid.reset_grid()
        }
        else{
            let options_list = ["Present", "Absent", "On Leave", "Quarter Day", "Half Day", "Three Fourth Day", "Work From Home"]
            frm.set_df_property('details', 'options', options_list, frm.docname, 'attendance_status', child.name)
            frm.fields_dict['details'].grid.reset_grid()            
        }
	},
});
