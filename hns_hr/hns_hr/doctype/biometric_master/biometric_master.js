// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Biometric Master', {
	refresh(frm) {
        frm.add_custom_button(__('Atten Generate'), () => {
            let d = new frappe.ui.Dialog({
                title: 'Biometric Attendace',
                fields: [                                     
                    {
                        fieldtype: 'Datetime',
                        fieldname: 'fr_date',
                        label: 'From Date',
                        reqd: 1
                    },   
                    {
                        fieldtype: 'Datetime',
                        fieldname: 'to_date',
                        label: 'To Date',
                        reqd: 1
                    },
                    {
                        fieldtype: 'Link',
                        fieldname: 'employee',
                        label: 'Employee',
                        options: 'Employee',
                        get_query: function(doc, cdt, cdn) {
                            return {
                                filters: {
                                    status: "Active"
                                }
                            }
                        },
                    }
                ],
                size: 'small', // small, large, extra-large 
                primary_action_label: 'Generate',
                primary_action(values) {                    
                    frappe.call({
                        method: 'hns_hr.hns_hr.doctype.biometric_punch_data.biometric_punch_data.auto_biometric_data_post',
                        args:{
                            of_fr_date:values.fr_date,
                            of_to_date:values.to_date,
                            employee:values.employee || "",
                            doc_name:frm.doc.name || ""
                        },
                        freeze: true,
                        freeze_message: __("Please Wait Biometric Data Generating..."),
                        callback: function(response) {
                            if (!response.exc) {         
                                frappe.msgprint("Biometric Attendace Import Successfully")                                                       
                                frm.reload_doc();
                            } else {
                                console.error(response.exc);
                            }
                        }
                    });
                    d.hide();
                }
            });
            d.show();
            d.$wrapper.on('shown.bs.modal', function () {
                d.fields_dict.fr_date.$wrapper.find("input").focus();
            });
        }).css({
            'background-color':'black','color':'white',
        });
	},
});