frappe.ui.form.on('Additional Salary', {
    refresh(frm) {
        frappe.db.get_list("Hns Recovery Plan", {
            filters: {
                payment_doctype: "Additional Salary",
                payment_link: frm.doc.name,
            },
            fields: ["name"],
            limit: 1
        }).then(records => {
            if (!frm.is_new() && frm.doc.custom_is_bonus === 1 && frm.doc.docstatus == 1 && !records.length) {
                frm.add_custom_button(__('Bonus Adjust'), () => {
                    frm.events.open_bonus_dialog(frm);
                });
                frm.btn_hns("Bonus Adjust");
            }
        })
    },
    open_bonus_dialog(frm) {
        if (!frm.doc.employee) {
            return frappe.msgprint(__('Please select Employee before Bonus Adjustment.'));
        }
        if (!frm.doc.amount) {
            return frappe.msgprint(__('Please enter Amount before Bonus Adjustment.'));
        }
        if (!frm.doc.payroll_date && !frm.doc.date) {
            return frappe.msgprint(__('Please select Date before Bonus Adjustment.'));
        }
        const d = new frappe.ui.Dialog({
            title: "Bonus Adjustment",
            size: "large",
            fields: [
                {
                    fieldname: "date",
                    label: "New Recovery Date",
                    fieldtype: "Date",
                    reqd: 1,
                    default: frm.doc.payroll_date,
                    description:"If the bonus amount matches the recovery amount, then the date no longer matters. However, if any balance remains, that remaining amount is treated as a partial recovery and a new recovery entry is created for it.",
                },
                {
                    fieldname: "recovery_table",
                    label: "Recovery Plan",
                    fieldtype: "Table",
                    reqd: 1,
                    cannot_add_rows: 1,
                    cannot_delete_rows:1,
                    fields: [
                        {
                            fieldname: "recovery_plan",
                            label: "Hns Recovery Plan",
                            fieldtype: "Link",
                            options: "Hns Recovery Plan",
                            in_list_view: 1,
                            reqd: 1
                        },
                        {
                            fieldname: "date",
                            label: "Date",
                            fieldtype: "Date",
                            in_list_view: 1,
                            reqd: 1,
                            read_only : 1,
                        },
                        {
                            fieldname: "installment_amount",
                            label: "Installment Amount",
                            fieldtype: "Float",
                            in_list_view: 1,
                            reqd: 1,
                            read_only : 1,
                        }
                    ]
                }
            ],

            primary_action_label: "Submit",
            primary_action(values) {
                process_bonus_adjustment(frm, d);
            }
        });

        d.show();
        set_dialog_date_limits(d, d.get_value("date"));
        d.fields_dict.recovery_table.grid.wrapper.on(
            "click",
            ".grid-row-check",
            () => {
                setTimeout(() => validate_running_total(frm, d), 100);
            }
        );

        frappe.db.get_list("Hns Recovery Plan", {
            filters: {
                employee: frm.doc.employee,
                status: "Active"
            },
            fields: ["name", "installment_amount","date"],
            order_by: "date",
            limit: 1000
        }).then(records => {
            if (!records.length) {
                frappe.msgprint(__('No Active Recovery Plans Found for this Employee.'));
                return;
            }

            d.fields_dict.recovery_table.df.data = records.map(r => ({
                recovery_plan: r.name,
                installment_amount: r.installment_amount,
                date: r.date
            }));

            d.fields_dict.recovery_table.grid.refresh();
        });
    }
});

function validate_running_total(frm, d) {
    const grid = d.fields_dict.recovery_table.grid;
    const selected = grid.get_selected_children();
    const bonus_amount = flt(frm.doc.amount);

    let total = 0;
    let last_amt = 0;

    selected.forEach(row => {
        const amt = flt(row.installment_amount);
        total += amt;
        last_amt = amt;
    });
    // console.log("line 109",total)
    const diff = total - bonus_amount;
    // console.log("diff",diff ,"last_amt",last_amt)
    if (total <= bonus_amount || (diff > 0 && diff < last_amt)) {
        // console.log("total",total ,"diff",diff ,"last_amt",last_amt)
        // console.log("line 113")
        return;
    }

    frappe.msgprint(
        __('Selected Recovery Amount ₹{0} cannot be MORE than Bonus Amount ₹{1}', [
            total,
            bonus_amount
        ])
    );

    
    const last_row = grid.grid_rows
        .filter(r => r.doc && r.doc.__checked)
        .pop();

    if (last_row) last_row.select(false);
}

function process_bonus_adjustment(frm, d) {

    const selected_rows = d.fields_dict.recovery_table.grid.get_selected_children();
    dialog_date = d.get_value("date");
    if (!selected_rows.length) {
        return frappe.msgprint(__('Please select at least one Recovery Plan.'));
    }

    const bonus_amount = flt(frm.doc.amount);
    const selected_total = selected_rows.reduce(
        (sum, r) => sum + flt(r.installment_amount),
        0
    );

    if (selected_total < bonus_amount) {
        return frappe.msgprint(
            __('Selected Recovery Amount ₹{0} cannot be LESS than Bonus Amount ₹{1}', [
                selected_total,
                bonus_amount
            ])
        );
    }
    const diff_amt = selected_total - bonus_amount;
    const last_row = selected_rows[selected_rows.length - 1];
    const r_doc = last_row.recovery_plan;

    frappe.db.get_value("Hns Recovery Plan", r_doc, ["reference_doctype","name"] ,(r) => {
        let last_reference_doctype = "";

        if (r && r.reference_doctype && r.name) {
            last_reference_doctype = r.reference_doctype;
            ref_recovery_doc = r.name;
            // console.log("line 158", ref_recovery_doc);
        }
        if (diff_amt > 0) {
            frappe.call({
                method: "hns_hr.custom_additonalsalary.create_recovery_plan",
                args: {
                    employee: frm.doc.employee,
                    employee_name: frm.doc.employee_name,
                    payroll_date: dialog_date ,
                    diff_amt: diff_amt,
                    docname: frm.doc.name,
                    last_reference_doctype: last_reference_doctype ,
                    ref_recovery_doc:ref_recovery_doc
                },
                callback: function (res) {
                    // console.log("Recovery plan created", res);
                }
            });
        }
    });
    let total_rows = selected_rows.length;
    selected_rows.forEach((row,index) => {
        let ded_amt = flt(row.installment_amount);
        if (index === total_rows - 1 && diff_amt > 0) {
            ded_amt = flt(row.installment_amount) - diff_amt;

            if (ded_amt < 0) {
                ded_amt = 0;
            }
        }
        frappe.db.set_value("Hns Recovery Plan", row.recovery_plan, {
            payment_doctype: "Additional Salary",
            ded_date: frm.doc.payroll_date,
            payment_link: frm.doc.name,
            ded_amt: ded_amt,
            status:"Recovered"
        });
    });

    frappe.msgprint(__('Recovery Plans successfully linked with this Bonus.'));
    d.hide();
}
function set_dialog_date_limits(d) {
    const today = new Date();
    const currentMonthStart = new Date(today.getFullYear(), today.getMonth(), 1);
    d.fields_dict.date.datepicker.update({
        minDate: currentMonthStart
    });
}

