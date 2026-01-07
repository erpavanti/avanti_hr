frappe.ui.form.on("Payroll Entry",{
    before_save: function(frm){
        Get_Checkin_Summary(frm)
        // Get_Shift_Hours(frm)
        // Get_Monthly_Hours(frm)
    },
    validate_attendance: function(frm){
        Get_Checkin_Summary(frm)
        // Get_Shift_Hours(frm)
        // Get_Monthly_Hours(frm)
    }
})

function Get_Checkin_Summary(frm) {
    if(frm.doc.employees.length > 0){
        const employees = frm.doc.employees
        for (let i=0; i < employees.length; i++){
            const child = employees[i]
            frappe.call({
                method: 'hns_hr.custom_payroll_entry.Get_Checkin_Summary',
                args: {
                    employee: child.employee,
                    start_date: frm.doc.start_date,
                    end_date: frm.doc.end_date
                },
                callback: function (r) {
                    if (r.message) {
                        let data = r.message
                        data.forEach(function(row) {
                            if (row.employee_code === child.employee){
                                child.custom_working_hours = row.total_present_hours                                
                                child.custom_overtime_hours = row.total_approved_overtime_hours                                
                                child.custom_shift_hours = row.total_shift_hours                                
                                child.custom_monthly_shift_hours = row.monthly_shift_hours                                
                            }
                        })
                    }
                }
            })
        }
    }
}

function Get_Shift_Hours(frm) {
    if(frm.doc.employees.length > 0){
        const employees = frm.doc.employees
        for (let i=0; i < employees.length; i++){
            const child = employees[i]
            frappe.call({
                method: 'hns_hr.custom_payroll_entry.Get_Shift_Hours',
                args: {
                    employee: child.employee,
                    start_date: frm.doc.start_date,
                    end_date: frm.doc.end_date
                },
                callback: function (r) {
                    if (r.message) {
                        let data = r.message
                        if (child.employee == data[0].employee){
                            child.custom_shift_hours = data[0].total_shift_hours
                        }
                    }
                }
            })
        }
    }
}
function Get_Monthly_Hours(frm) {
    if(frm.doc.employees.length > 0){
        const employees = frm.doc.employees
        for (let i=0; i < employees.length; i++){
            const child = employees[i]
            frappe.call({
                method: 'hns_hr.custom_payroll_entry.Get_Monthly_Hours',
                args: {
                    employee: child.employee,
                    start_date: frm.doc.start_date,
                    end_date: frm.doc.end_date
                },
                callback: function (r) {
                    if (r.message) {
                        let data = r.message
                        if (child.employee == data[0].employee){
                            child.custom_monthly_shift_hours = data[0].total_shift_hours
                        }
                    }
                }
            })
        }
    }

}