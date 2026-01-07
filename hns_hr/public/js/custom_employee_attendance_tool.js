frappe.ui.form.on("Employee Attendance Tool",{
    refresh:function(frm){
        frm.trigger("custom_mark_attendance");
        $('.btn-primary:contains("Mark Attendance")').hide();
    },
    
    date: function(frm) {
        if (frm.doc.date) {
            var selectedDate = new Date(frm.doc.date);
            var dayOfWeek = selectedDate.toLocaleDateString('en-US', { weekday: 'long' });
            frappe.msgprint({
                title: __('Day Of The Week'),
                indicator: 'green',
                message: __(dayOfWeek)
            });
        }
    },
    
    custom_mark_attendance(frm) {
        frm.add_custom_button(__('Mark Attendance.'), () => {
            // frappe.prompt([
            //     {
            //         label: 'Attendance Category',
            //         fieldname: 'custom_attendance_category',
            //         fieldtype: 'Data',
            //         default: 'Holiday',
            //         reqd:1
            //     },
            //     {
            //         label: 'Attendance Remark',
            //         fieldname: 'custom_attendance_remark',
            //         fieldtype: 'Data',
            //         reqd:1
            //     },
            // ], (values) => {
                // if (frm.employees.length === 0) {
                //     frappe.msgprint({
                //         message: __("Attendance for all the employees under this criteria has been marked already."),
                //         title: __("Attendance Marked"),
                //         indicator: "green"
                //     });
                //     return;
                // }
                const marked_employees = frm.get_field("unmarked_employees_multicheck")?.get_checked_options() || [];
                if (marked_employees.length === 0) {
                    frappe.throw({
                        message: __("Please select the employees you want to mark attendance for."),
                        title: __("Mandatory")
                    });
                }
    
                if (!frm.doc.status) {
                    frappe.throw({
                        message: __("Please select the attendance status."),
                        title: __("Mandatory")
                    });
                }
                // const marked_employees = frm.employees_multicheck.get_checked_options();
                
                // let employee = "";
                frappe.call({
                    method: "hns_hr.custom_employee_attendance_tool.mark_employee_attendance",
                    args: {
                        employee_list: marked_employees,
                        status: frm.doc.status,
                        date: frm.doc.date,
                        late_entry: frm.doc.late_entry,
                        early_exit: frm.doc.early_exit,
                        shift: frm.doc.shift,
                        attendance_category: frm.doc.attendance_category,
                        attendance_remark: frm.doc.attendance_remark,
                    },
                    freeze: true,
                    freeze_message: __("Marking Attendance")
                }).then((r) => {
                    if (!r.exc) {
                        frappe.show_alert({ message: __("Attendance marked successfully"), indicator: "green" });
                        frm.refresh();
                    }
                });
            // }) 
        });
        frm.btn_hns("Mark Attendance.");
	},
// ------------------------------------------Start----Komal----18-07-2025---------Add department category filter-----by dhaval sir-------------
    skip_today_weekoff: function(frm)
    {
        frm.trigger("load_employees");
    },
    department_category: function(frm)
    {
        frm.trigger("load_employees");
    },
    load_employees: function(frm)
    {
        if (!frm.doc.date) return;
        frappe.call({
            method:"hns_hr.custom_employee_attendance_tool.get_employees",
            args: {
                date: frm.doc.date,
                department: frm.doc.department,
                branch: frm.doc.branch,
                company: frm.doc.company,
                employment_type: frm.doc.employment_type,
                designation: frm.doc.designation,
                employee_grade: frm.doc.employee_grade,
                department_category : frm.doc.department_category,
                today_woff: frm.doc.skip_today_weekoff
            },
            freeze: true,
			freeze_message: __("...Fetching Employees"),
            callback:function(r){
                if(r.message)
                {   
                    // frm.employees = r.message["unmarked"];

                    // if (r.message["unmarked"].length > 0) {
                    //     unhide_field("unmarked_attendance_section");
                    //     unhide_field("attendance_details_section");
                    //     frm.events.show_unmarked_employees(frm, r.message["unmarked"]);
                    // } else {
                    //     hide_field("unmarked_attendance_section");
                    //     hide_field("attendance_details_section");
                    // }
    
                    // if (r.message["marked"].length > 0) {
                    //     unhide_field("marked_attendance_html");
                    //     frm.events.show_marked_employees(frm, r.message["marked"]);
                    // } else {
                    //     hide_field("marked_attendance_html");
                    // }

                    unmarked_employees = r.message["unmarked"].length;
                    half_day_marked_employees = r.message["half_day_marked"].length;
                    if (r.message["marked"].length > 0) {
                        unhide_field("marked_attendance_section");
                        frm.events.show_marked_employees(frm, r.message["marked"]);
                    } else {
                        hide_field("marked_attendance_section");
                    }
                    if (unmarked_employees > 0 || half_day_marked_employees > 0) {
                        if (unmarked_employees) {
                            unhide_field("status");
                            unhide_field("unmarked_employee_header");
                        } else {
                            hide_field("status");
                            hide_field("unmarked_employee_header");
                        }
                        frm.events.show_employees_to_mark(
                            frm,
                            "unmarked_employees_html",
                            "unmarked_employees_multicheck",
                            r.message["unmarked"],
                        );
                        if (half_day_marked_employees) {
                            unhide_field("half_day_status");
                            unhide_field("half_day_marked_employee_header");
                        } else {
                            hide_field("half_day_status");
                            hide_field("half_day_marked_employee_header");
                        }
                        frm.events.show_employees_to_mark(
                            frm,
                            "half_marked_employees_html",
                            "half_marked_employees_multicheck",
                            r.message["half_day_marked"],
                        );
                        unmarked_employees && half_day_marked_employees
                            ? unhide_field("horizontal_break")
                            : hide_field("horizontal_break");
                        unhide_field("select_employees_section");
                        frm.trigger("set_primary_action");
                    } else {
                        frappe.msgprint({
                            message: __(
                                "Attendance for all the employees under this criteria has been marked already.",
                            ),
                            title: __("Attendance Marked"),
                            indicator: "green",
                        });
                    }
                }
    		}
    	});
    },
// ------------------------------------------End---Komal----18-07-2025---------Add department category filter-----by dhaval sir-------------
})

