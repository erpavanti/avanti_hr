// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Attendance Generation Tool", {
    refresh: function(frm) 
    {        
        frm.disable_save();

        frappe.ui.keys.on('ctrl+s', function(e) {
            e.preventDefault();
        });

        let current_month = moment().format("MMMM");
        frm.set_value("month", current_month);
        frm.refresh_field("month");

        frappe.call({
            method: "hns_hr.utils.get_year_list",
            callback: function (r) {
                if (r.message) {
                    frm.set_df_property("year", "options", r.message);
                    let current_year = moment().format("YYYY");
                    frm.set_value("year", current_year);
                    frm.refresh_field("year");
                }
            },
        });

        frm.add_custom_button(__('Save'), () => {
            generate_attendance_data(frm);
        })
        frm.btn_hns("Save");

        frm.set_query("department", function () 
        {
            return {
                filters : {
                    'company': frm.doc.company ? frm.doc.company : 'None',
                    'is_group': 0,
                    'disabled': 0
                }
            };
        });

        frm.set_query("employee", function() 
        {
            let filters = {
                'company': frm.doc.company ? frm.doc.company : 'None',
                'status': 'Active'
            };

            if(frm.doc.shift)
            {
                filters['default_shift'] = frm.doc.shift;
            }

            if(frm.doc.department)
            {
                filters['department'] = frm.doc.department;
            }

            return {
                filters
            }
        });
    },
    company: function(frm) 
    {
        if(frm.doc.department)
        {
            frm.set_value("department", '');
            frm.refresh_field("department");
        }
    },
    department: function(frm) 
    {
        if(frm.doc.employee)
        {
            frm.set_value("employee", '');
            frm.refresh_field("employee");
        }
    }
});

function generate_attendance_data(frm)
{
    frappe.call({
        method : "generate_attendance",
        doc : frm.doc,
        freeze: true,
        freeze_message : "Please Wait Untill Attendance Get Generated...",
        callback:function(r){            
            if(r.message){
                frappe.show_alert({
                    message:__(r.message + ' Attendance Marked'),
                    indicator:'green'
                }, 5);
            }
            else{
                frappe.show_alert({
                    message:__('Attendance not marked since there is no changes or new data'),
                    indicator:'yellow'
                }, 5);
            }
        }
    })
}