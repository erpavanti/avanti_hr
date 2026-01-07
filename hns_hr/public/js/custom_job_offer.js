frappe.ui.form.on('Job Offer', {
    custom_salary_structure: function (frm) {
        if (frm.doc.custom_salary_structure) {
            frappe.call({
                method: 'frappe.client.get',
                args: {
                    doctype: 'Salary Structure',
                    name: frm.doc.custom_salary_structure,
                },
                callback: function (r) {
                    if (r.message) {
                        const ss = r.message;

                        frm.clear_table('custom_job_offer_ctc_breakup');

                        if (ss.earnings) {
                            ss.earnings.forEach(earning => {
                                frm.add_child('custom_job_offer_ctc_breakup', {
                                    type: 'Earning',
                                    salary_component: earning.salary_component,
                                    amount: earning.amount,
                                });
                            });
                        }

                        if (ss.deductions) {
                            ss.deductions.forEach(deduction => {
                                frm.add_child('custom_job_offer_ctc_breakup', {
                                    type: 'Deduction',
                                    salary_component: deduction.salary_component,
                                    amount: deduction.amount,
                                });
                            });
                        }

                        frm.refresh_field('custom_job_offer_ctc_breakup');
                        frm.trigger("set_parent_label_options");
                        tot_earning_amt_update(frm);
                    }
                },
            });
        }
        else {
            frm.clear_table('custom_job_offer_ctc_breakup');
            frm.refresh_field('custom_job_offer_ctc_breakup');
        }
    },
    onload_post_render: function (frm) {
        frm.trigger("set_parent_label_options");
    },
    set_parent_label_options: function (frm) {
        const options = frm.events.get_parent_options(frm, "custom_job_offer_ctc_breakup");
        frm.fields_dict.custom_job_offer_ctc_breakup.grid.update_docfield_property("base_on","options",options);
    },
    get_parent_options: function (frm, table_field) {
        const items = frm.doc[table_field] || [];
        const main_items = ["","Salary"];
        
        items.forEach(row => {
            if (row.salary_component) {
                main_items.push(row.salary_component);
            }
        });

        return main_items.join("\n");
    
    },
    custom_salary: function(frm) {
        update_amount(frm);
        tot_earning_amt_update(frm);
    },
    before_save: function(frm) {
        validate_total_amount(frm);
    },

});
//Child Table
frappe.ui.form.on('Job Offer CTC Breakup', {
    custom_job_offer_ctc_breakup_delete: function (frm) {
        frm.trigger("set_parent_label_options");
        tot_earning_amt_update(frm);
    },
    custom_job_offer_ctc_breakup_add: function (frm) {
        frm.trigger("set_parent_label_options");
        tot_earning_amt_update(frm);
    },
    salary_component: function(frm, cdt, cdn) {
        frm.trigger("set_parent_label_options");
        update_amount(frm, cdt, cdn);
        tot_earning_amt_update(frm);
    },
    percentage: function(frm, cdt, cdn) {
        frm.trigger("set_parent_label_options");
        update_amount(frm, cdt, cdn);
        tot_earning_amt_update(frm);
    },
    base_on: function(frm, cdt, cdn) {
        update_amount(frm, cdt, cdn);
        tot_earning_amt_update(frm);
    },
    type: function(frm, cdt, cdn) {
        tot_earning_amt_update(frm);
    },
    amount: function(frm, cdt, cdn) {
        tot_earning_amt_update(frm);
    }
});
//Update Amount Select Base On
function update_amount(frm, cdt, cdn) {
    const salary = frm.doc.custom_salary;
    if (salary) {
        const row = locals[cdt][cdn];
        if (!row.base_on) {
            frappe.model.set_value(row.doctype, row.name, 'amount', null);
        } else if (row.percentage) {
            if (row.base_on === row.salary_component) {
                frappe.model.set_value(row.doctype, row.name, 'amount', null);
            } else if (row.base_on === 'Salary') {
                const amount = Math.round((salary * row.percentage) / 100);
                frappe.model.set_value(row.doctype, row.name, 'amount', amount);
            } else {
                const component = frm.doc.custom_job_offer_ctc_breakup.find(r => r.salary_component === row.base_on);
                if (component && component.amount) {
                    const amount = Math.round((component.amount * row.percentage) / 100);
                    frappe.model.set_value(row.doctype, row.name, 'amount', amount);
                } else {
                    frappe.model.set_value(row.doctype, row.name, 'amount', null);
                }
            }
        }
    }
    frm.refresh_field('custom_job_offer_ctc_breakup');
}
//Validation on Child Amount & Salary Match
function validate_total_amount(frm) {
    const salary = frm.doc.custom_salary;
    let total_amount = 0;

    frm.doc.custom_job_offer_ctc_breakup.forEach(row => {
        if(row.type === 'Earning'){
            total_amount += row.amount || 0;
        }
    });
    if (total_amount !== salary) {
        frappe.msgprint({
            title: __('Error'),
            message: __('The Total amount ({0}) in the breakup rows does not match the salary ({1}).', [total_amount, salary]),
            indicator: 'red',
        });
        frappe.validated = false;
    }
}

function tot_earning_amt_update(frm){
    const salary = frm.doc.custom_salary;
    let total_amount = 0;
    if(salary){
        frm.doc.custom_job_offer_ctc_breakup.forEach(row => {
            if(row.type === 'Earning'){
                total_amount += row.amount || 0;
            }
        });
        frm.set_value('custom_total_earning_amount', total_amount);
    }
    if(salary && frm.doc.custom_total_earning_amount){
        diff_salary_total_earning = salary - frm.doc.custom_total_earning_amount;
        frm.set_value('custom_diff_salary__total_earning_amount', diff_salary_total_earning);
    }

}