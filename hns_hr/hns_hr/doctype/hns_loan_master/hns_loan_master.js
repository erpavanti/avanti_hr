// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Loan Master", {
    refresh: function(frm) {
        frm.set_query("bank_account", () => {
            return {
                filters: {
                    is_group: 0,
                    company: frm.doc.company
                }
            };
        });

        frm.set_query("loan_account", () => {
            return {
                filters: {
                    is_group: 0,
                    company: frm.doc.company
                }
            };
        });

        if (frm.is_new()) {
            frm.fields_dict.loan_ledger.$wrapper.empty(); 
            return; 
        }

        if(frm.is_new() && frm.doc.apply_date)
        {
            set_date_limits(frm);
        }

        frappe.call({
            method: "hide_generate_button",
            doc: frm.doc,
            callback: function(r){
                if (!r.message) return;
                
                if (r.message && r.message.disbursement){
                    frm.set_df_property("generate", "hidden", 1);
                }
                else{
                    frm.set_df_property("generate", "hidden", 0);
                }

                if (r.message && r.message.recovery){
                    frm.set_df_property("generate_", "hidden", 1);
                }
                else{
                    frm.set_df_property("generate_", "hidden", 0);
                }
            }
        })

        frappe.call({
            method: "generate_disbursement_recovery_payment_details",
            doc: frm.doc,
            callback: function(r) {
                if (r.message  && r.message.length > 0) {
                    let rows = r.message;
                    console.log("line 16", rows);

                    let totalCr = 0;
                    let totalDr = 0;

                    let html = `
                        <table class="table table-bordered">
                            <thead style="background-color:#cdcad3">
                                <tr>
                                    <th>Date</th>
                                    <th>Description</th>
                                    <th>Cr Amt</th>
                                    <th>Dr Amt</th>
                                    <th>Ref Link</th>
                                </tr>
                            </thead>
                            <tbody style="background-color:#f7f8f9">
                    `;

                    rows.forEach(row => {
                        console.log("line 33",row)
                        if (row.type === "Disbursement") {
                            totalDr += row.amount;
                            html += `
                                <tr>
                                    <td>${frappe.datetime.str_to_user(row.date)}</td>
                                    <td>Loan Disbursement</td>
                                    <td></td>
                                    <td>${row.amount}</td>
                                    <td><a href="/app/hns-disbursement-plan/${row.id}" target="_blank">${row.id}</a></td>
                                </tr>
                            `;
                        } else if (row.type === "Recovery") {
                            totalCr += row.amount;
                            html += `
                                <tr>
                                    <td>${frappe.datetime.str_to_user(row.date)}</td>
                                    <td>Loan Recovered</td>
                                    <td>${row.amount}</td>
                                    <td></td>
                                    <td><a href="/app/hns-recovery-plan/${row.id}" target="_blank">${row.id}</a></td>
                                </tr>
                            `;
                        }
                    });

                    // start -- jagruti -- 12-11-2025 -- Total of Cr Amt and Dr Amt
                    html += `<tr>
                                <th colspan=2>Total</th>
                                <td>${totalCr}</td>
                                <td>${totalDr}</td>
                                <td></td>
                            </tr>`;

                    html += `</tbody></table>`;
                    frm.fields_dict.loan_ledger.$wrapper.html(html);

                    // end -- jagruti -- 12-11-2025 -- Total of Cr Amt and Dr Amt
                }
                else {
                    frm.fields_dict.loan_ledger.$wrapper.empty();
                }
            }
        });
    },
    // generate: function(frm) {
    //     if (frm.doc.frequency === 'Monthly' && !frm.doc.__unsaved) {
    //         frm.set_df_property("generate", "hidden", 1);
    //         frappe.call({
    //             method: "generate_disbursement",
    //             doc: frm.doc,
    //             callback: function(r) {
    //                 if (r.message == "true") {
    //                     frappe.msgprint(__('Created Disbursement Plan'));
    //                 }
    //                 else{
    //                     frappe.msgprint(__('Disbursement Plan Already Exists For This Loan Master'));
    //                 }
    //             }
    //         });
    //     }
    //     else{
    //         frappe.msgprint(__('First Save The Document.'));
    //     }
    // },
    // generate_: function(frm) {
    //     if (!frm.doc.__unsaved) {
    //         frm.set_df_property("generate_", "hidden", 1);
    //         frappe.call({
    //             method: "generate_recovery_plan",
    //             doc: frm.doc,
    //             callback: function(r) {
    //                 if (r.message == "true") {
    //                     frappe.msgprint(__('Created Recovery Plan'));
    //                 }
    //                 else{
    //                     frappe.msgprint(__('Recovery Plan Already Exists For This Loan Master'));
    //                 }
    //             }
    //         });
    //     }
    //     else{
    //         frappe.msgprint(__('First Save The Document.'));
    //     }
    // },
    apply_date: function(frm) {
        set_date_limits(frm);

        // Auto-clear wrong values
        if (frm.doc.disbursement_start_dt && frm.doc.disbursement_start_dt < frm.doc.apply_date) {
            frm.set_value('disbursement_start_dt', '');
        }

        if (frm.doc.recovery_start_dt && frm.doc.recovery_start_dt < frm.doc.apply_date) {
            frm.set_value('recovery_start_dt', '');
        }
    }
});

function set_date_limits(frm) {
    if (frm.doc.apply_date) {
        frm.fields_dict['disbursement_start_dt'].datepicker.update({
            minDate: frappe.datetime.str_to_obj(frm.doc.apply_date)
        });
        frm.fields_dict['recovery_start_dt'].datepicker.update({
            minDate: frappe.datetime.str_to_obj(frm.doc.apply_date)
        });
    }
}


