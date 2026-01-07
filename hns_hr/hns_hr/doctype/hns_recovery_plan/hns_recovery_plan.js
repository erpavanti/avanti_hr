// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Recovery Plan", {
	payment_link: function(frm) {
        if (frm.doc.payment_link){ 
            frappe.db.get_value("Payment Entry", {"name":frm.doc.payment_link},["posting_date","paid_amount"])
                .then(doc => {
                    frm.set_value('ded_date', doc.message.posting_date);
                    frm.set_value('ded_amt', doc.message.paid_amount);
            });
        }
        else{
            frm.set_value('ded_date', "");
            frm.set_value('ded_amt', "");
        }
    },
    validate: function(frm) {
        if (frm.doc.installment_amount !== frm.doc.ded_amt && frm.doc.payment_link) {
            frappe.msgprint(__('Installment Amount and Deduction Amount must be equal.'));
            frappe.validated = false;
        }
    }
})

