// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Loan Transaction', {
    onload:function(frm) {
        frm.set_query('hns_loan_master', () => {
            return {
                filters: {
                    docstatus: 1
                }
            }
        });
        load_disbasement_options(frm);
    },
    hns_loan_master:function(frm) {
        load_disbasement_options(frm);
    }
});

function load_disbasement_options(frm) {
    if (!frm.doc.hns_loan_master) return;

    frappe.db.get_doc('Hns Loan Master', frm.doc.hns_loan_master).then(doc => {
        let options = (doc.hns_disbursement_plan || [])
            .filter(row => row.date && row.amount)
            .map(row => {
                let date = frappe.datetime.str_to_user(row.date);
                return `${date}~${row.amount}~${doc.party}`;
            });
        let field = frm.fields_dict.disbursement_plan;
        if (field && field.set_data) {
            field.set_data(options);
        }
    });
}



