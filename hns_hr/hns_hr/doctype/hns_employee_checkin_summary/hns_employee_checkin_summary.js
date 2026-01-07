// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Employee Checkin Summary", {
	refresh(frm) {
        if(!frm.is_new()){
            let non_changable_fields = [
                'employee_code', 'date', 'shift'
            ]
            non_changable_fields.forEach(function(f){
                frm.set_df_property(f, 'read_only', 1)
            })
        }
        // var attendance_status_string = frappe.boot['Doctype~Hns Payroll Parameters~attendance_status'];
        // if(attendance_status_string){
        //     attendance_status_string += ", Absent-Weekly Off, Absent-Holiday, NA"
        //     let options_list = attendance_status_string.split(",").map(attendance_status_string => attendance_status_string.trim());
        //     frm.set_df_property('log_type', 'options', options_list)
        // }
        // else{
        //     let options_list = [
        //         "Present", "On Leave",
        //         "Absent", "Absent-Weekly Off", "Absent-Holiday",
        //         "Quarter Day", "Half Day", "Three Fourth Day",
        //         "Work From Home", "NA"
        //     ]
        //     frm.set_df_property('status', 'options', options_list)
        // }
	},
});
