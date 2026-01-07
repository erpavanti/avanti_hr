// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Disbursement Plan', {
    refresh: function (frm) {
        //Duplicate dropdown hide
		$("a.dropdown-item:contains('Duplicate')").closest('li').hide();
		frappe.ui.keys.add_shortcut({
			shortcut: "shift+d",
			action: () => frappe.msgprint("You don't create Duplicate Document"),
			description: __("Duplicate Document"),
		});

        // start -- jagruti -- 13-12-2025 -- Create JV from Disbursement
        frm.add_custom_button(__("Create Journal Entry"), function () {
            frappe.call({
                method: "create_journal_entry",
                doc: frm.doc,
                callback: function(r) {
                    if (r.message) {
                        var data = r.message;
                        frappe.model.sync(data);
                        frappe.set_route("Form", data.doctype, data.name);
                    }
                }
            });
        }, __("Create"));
        // end -- jagruti -- 13-12-2025 -- Create JV from Disbursement
    },
	accounts_payment_link: function(frm) {
        if (frm.doc.accounts_payment_link){ 
            frappe.db.get_value("Journal Entry", {"name":frm.doc.accounts_payment_link},["posting_date","total_debit"])
                .then(doc => {
                    frm.set_value('actual_date',doc.message.posting_date);
                    frm.set_value('actual_amt',doc.message.total_debit);
            });
        }
        else{
            frm.set_value('actual_date', " ");
            frm.set_value('actual_amt', " ");
        }
    },
    validate: function(frm) {
        if (frm.doc.amount_disbursed !== frm.doc.actual_amt) {
            frappe.msgprint(__('Disbursement Amount and Actual Amount must be equal.'));
            frappe.validated = false;
        }
    }
})
