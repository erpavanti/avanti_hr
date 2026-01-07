frappe.ui.form.on("Attendance", {
	refresh: function(frm,cdt,cdn) {
        let child = locals[cdt][cdn]
        var attendance_status_string = frappe.boot['Doctype~Hns Payroll Parameters~attendance_status'];
        if(attendance_status_string){
            let options_list = attendance_status_string.split(",").map(attendance_status_string => attendance_status_string.trim());
            frm.set_df_property('status', 'options', options_list)
        }
        else{
            let options_list = ["Present", "Absent", "On Leave", "Quarter Day", "Half Day", "Three Fourth Day", "Work From Home"]
            frm.set_df_property('status', 'options', options_list)
        }
	},
});
