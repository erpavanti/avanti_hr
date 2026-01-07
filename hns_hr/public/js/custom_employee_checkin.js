frappe.ui.form.on('Employee Checkin', {
    validate: function (frm) {
        frappe.call({
            method: "hns_hr.custom_employee_checkin.emp_chk_in_time_second",
            args: {
                doc: frm.doc,
                employee: frm.doc.employee,
                time: frm.doc.time
            },
            // freeze: true,
            // async: true,
            callback: function(r) {
                if(r.message) {
                    frappe.msgprint({
                        title: __('Validation Error'),
                        indicator: 'red',
                        message: __(`This employee already has a log with the same timestamp.<br><b>{0}</b>`,[`<a href = ${frappe.utils.get_form_link("Employee Checkin",r.message)} target = "_blank">${r.message}</a>`]),
                    });
                    frappe.validated = false;
                }
            }
        });
    },
})