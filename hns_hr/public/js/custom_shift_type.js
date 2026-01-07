frappe.ui.form.on('Shift Type', {
    refresh: function (frm) {
        frm.set_query("custom_shift_category", function () {
            return {
                filters: {
                    name: ['!=', frm.doc.name],
                    custom_shift_category: ['is', "not set"]
                },
            };
        })

        if (frm.doc.__islocal) return;
        frm.add_custom_button(
            __("Set Check In Time"),
            () => {
                frappe.call({
                    method: "hns_hr.custom_shift_type.employee_checkin",
                    args: {
                        'shift_type' : frm.doc.name
                    },
                    freeze: true,
                    freeze_message: __("Please Wait Untill Date Get Updated..."),
                    callback: function(r) {
                        console.log(r.message)
                        if (r.message) {
                            frappe.show_alert({
                                message:__(r.message + ' Employee Entry checkin'),
                                indicator:'green'
                            }, 5);
                        }
                    }
                })
                
            },
            __("Actions"),
        );
	}
})