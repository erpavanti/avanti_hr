frappe.ui.form.on("Holiday List",{
    custom_remove_from_holidays: function(frm){
        if (frm.doc.custom_week_of_month.length > 0){
            frappe.call({
                "method": 'hns_hr.custom_holiday_list.get_holidays',
                "args": 
                {
                    "holidays": frm.doc.holidays,
                    "week_of_month":frm.doc.custom_week_of_month
                },
                callback: function (r) {
                    if (r.message) {
                        let data = r.message
                        frm.set_value("holidays",data)
                        frm.refresh_field("holidays")
                    }
                }
            })
        }
        else{
            frappe.throw(__("Please Select Week of Month"))
        }
        
    }
})