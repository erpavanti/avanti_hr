// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Lead Bulk Mail', {
    onload: function(frm) {
        frm.disable_save();
        frm.scroll_to_field("news_letter");

        if (frm.doc.news_letter) {
            leads(frm);
        }
    },
    refresh: function(frm) {
        frappe.ui.keys.on('ctrl+s', function(e) {
            e.preventDefault();
        });
        send_mail(frm)
    },
    news_letter: function(frm) {
        frm.clear_table('hns_bulk_lead_details');
        frm.refresh_field('hns_bulk_lead_details');
        get_leads(frm);
    }
});

frappe.ui.form.on('Hns Bulk Lead Details', {
    hns_bulk_lead_details_add: function(frm) {
        send_mail(frm)
    },
    hns_bulk_lead_details_remove: function(frm) {
        send_mail(frm)
    }
})

function get_leads(frm) {
    if(frm.doc.news_letter){
        frappe.call({
            method: "lead_data",
            doc: frm.doc,
            freeze: true,
            freeze_message: __("Please Wait Untill Lead Data Gets Fetch..."),
            callback: function (r) {
                if (r.message) {
                    frm.set_value("hns_bulk_lead_details", r.message);
                    frm.refresh_field("hns_bulk_lead_details");
                    send_mail(frm)
                }
            },
        });
    }
    else{
        send_mail(frm)
    }
}

function send_mail(frm){
    if(frm.doc.hns_bulk_lead_details.length > 0){
        frm.add_custom_button(__('Send'), function () {
            if(frm.doc.news_letter){
                if(Object.keys(frm.get_selected()).length != 0  && frm.get_selected().hns_bulk_lead_details.length > 0){
                    frappe.call({
                        method: "send_mail",
                        doc: frm.doc,
                        args: {
                            "selected_mails" : frm.get_selected()
                        },
                        freeze: true,
                        freeze_message: __("Queued {0} emails", [frm.get_selected().hns_bulk_lead_details.length]),
                        callback: function (r) {
                            if (r.message) {
                                frappe.show_alert({
                                    message:__('Email Sent'),
                                    indicator:'green'
                                }, 3);
                                frm.reload_doc();
                            }
                        },
                    });
                }
                else{
                    frappe.throw(__("Please Select Bulk Lead Details To Send Email"))
                }
            }
            else{
                frappe.throw(__("Please Select News Letter To Send Email"))
            }
        })
        frm.btn_hns("Send")
    }
    else{
        frm.remove_custom_button(__('Send'))
    }
}
