// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

// #--------------------------------------------------------- Rajeev Dev Hns Manuall Payroll ---------------------------------------------------------#
frappe.ui.form.on("Hns Manual Payroll", {
    onload:function(frm)
    {
        update_dynamic_labels(frm);
    },
    refresh: function(frm)
    {
        
        frappe.call({
            method:"get_series",
            doc:frm.doc,
            callback:function(r){
                frm.set_df_property("je_series","options",r.message)
                frm.set_df_property("je_net_salary_series","options",r.message)
            }
        });

        frm.set_query("employee_gl_account",function(){
            return{
                filters:{
                    "company":frm.doc.company
                }
            }
        });

        var grid = frm.fields_dict['items'].grid;
		frappe.model.user_settings.save(frm.doc.doctype, "GridView", null).then((r) => {
			frappe.model.user_settings[frm.doc.doctype] = r.message || r;
			grid.reset_grid();
		});

        update_dynamic_labels(frm);

        frm.btn_hns("fetch_employee");

        if(frm.doc.docstatus == 1)
        {
            frm.set_df_property("fetch_employee", "hidden", 1);
        }
        
        // #---------------------------- 06-06-2025 Rajeev Dev Fetch Data From Hns Emp Checking Summary --------------------------# 
        if(frm.is_new()){
            frm.add_custom_button(__("Fetch Data"), function() {
               
                if (!frm.doc.date) {
                    frappe.throw(__('Please fill in the Date field. Date is required.'));
                }
                if (!frm.doc.work_days) {
                    frappe.throw(__('Please fill in the Work Days field. It is mandatory.'));
                }

                pf_esi_calculation(frm);

                frappe.call({
                    method: "hns_employee_check",
                    doc : frm.doc,
                    freeze: true,
                    async: true,
                    callback: function(r) {
                        if(r.message) {
                            // console.log("line 77",r.message)
                            frm.clear_table("items");
                            r.message.forEach(e => {
                                // console.log("line 79",e)
                                if(e.basic > 0 && e.salary_type)
                                {
                                    // console.log("line 79",e.basic)
                                    const row  = frm.add_child("items");
                                    frappe.model.set_value(row.doctype, row.name, 'employee', e.employee_code);
                                    frappe.model.set_value(row.doctype, row.name, 'present', e.present_days);
                                    frappe.model.set_value(row.doctype, row.name, 'salary_type', e.salary_type);
                                    frappe.model.set_value(row.doctype, row.name, 'basic', e.basic);
                                    frappe.model.set_value(row.doctype, row.name, 'salary_structure', e.salary_structure);
                                    frappe.model.set_value(row.doctype, row.name, 'work_days', frm.doc.work_days);

                                    calculate_overtime(frm, e.employee_code, e.basic, row);
                                }
                            });
                            frm.refresh_field("items");
                        }
                        else
                        {
                            frappe.msgprint("Employee Not Found");
                        }
                    }
                });
            })
            frm.btn_hns("Fetch Data");
        }
        // #-------------------------------------- 06-06-2025 Rajeev Dev End -------------------------------------------# 

        if(frm.doc.docstatus == 0)
        {
            frm.add_custom_button(__('Fetch Loan Data'), function () {
                frm.events.fetch_loan(frm);
            });
            frm.btn_hns("Fetch Loan Data");
        }
        // if(frm.doc.docstatus == 0)
        // {
        //     frm.add_custom_button(__('Fetch Bonus'), function () {
        //         frm.events.fetch_bonus_amt(frm);
        //     });
        //     frm.btn_hns("Fetch Bonus");
        // }
        let flag = frappe.boot["Doctype~Hns Manual Payroll~Earning Deduction Base On Salary Structure"].toLowerCase();
        // console.log("Final Flag:", flag);
        var grid = frm.fields_dict['items'].grid;

        if (flag && flag == 'true') 
        {
            // console.log("line 115");
            grid.update_docfield_property("pf", "hidden", 1);
            grid.update_docfield_property("esic", "hidden", 1);
            grid.update_docfield_property("ptax", "hidden", 1);
            grid.update_docfield_property("tds", "hidden", 1);
            frm.set_df_property("total_pf", "hidden", 1);
            frm.set_df_property("total_esic", "hidden", 1);
            frm.set_df_property("total_ptax", "hidden", 1);
            frm.set_df_property("total_tds", "hidden", 1);
            frm.set_df_property("total_deduction_amt", "hidden", 1);
            frm.set_df_property("total_additional_amt", "hidden", 1);

            grid.update_docfield_property("earning", "hidden", 0);
            grid.update_docfield_property("deduction", "hidden", 0);
            frm.set_df_property("total_earning", "hidden", 0);
            frm.set_df_property("total_deduction", "hidden", 0);
            grid.update_docfield_property("earning_html", "hidden", 0);
            grid.update_docfield_property("deduction_html", "hidden", 0);

        } 
        else 
        {
            // console.log("line 123");
            grid.update_docfield_property("pf", "hidden", 0);
            grid.update_docfield_property("esic", "hidden", 0);
            grid.update_docfield_property("ptax", "hidden", 0);
            grid.update_docfield_property("tds", "hidden", 0);
            frm.set_df_property("total_pf", "hidden", 0);
            frm.set_df_property("total_esic", "hidden", 0);
            frm.set_df_property("total_ptax", "hidden", 0);
            frm.set_df_property("total_tds", "hidden", 0);
            frm.set_df_property("total_deduction_amt", "hidden", 0);
            frm.set_df_property("total_additional_amt", "hidden", 0);

            grid.update_docfield_property("earning", "hidden", 1);
            grid.update_docfield_property("deduction", "hidden", 1);
            frm.set_df_property("total_earning", "hidden", 1);
            frm.set_df_property("total_deduction", "hidden", 1);
            grid.update_docfield_property("earning_html", "hidden", 1);
            grid.update_docfield_property("deduction_html", "hidden", 1);
        }

        if (frm.doc.docstatus == 1) {

            frappe.call({
                method: 'has_journal_entry',
                doc : frm.doc,
                callback(r) {
                    if (!r.exc && !r.message) {
                        frm.add_custom_button(__('Submit Journal Entry'), () => {
                            frappe.confirm('Create and Submit Journal Entry?',() => {
                                frappe.call({
                                    method: 'submit_journal_entries',
                                    doc:frm.doc,
                                    freeze: true,
                                    callback(res) {
                                        if (!res.exc) {
                                            frappe.msgprint(__('Journal Entry Created Successfully'));
                                            // frm.reload_doc();
                                        }
                                    }
                                });
                            });
    
                        },"Actions")
                    }
                }
            });
            frm.btn_hns("Actions");
            frappe.call({
                method: 'has_bank_entry',
                doc : frm.doc,
                callback(r) {
                    if (!r.exc && !r.message) {
                        frm.add_custom_button(__('Net Salary Posting'), () => {
                            let d = new frappe.ui.Dialog({
                                title: 'Bank Entry',
                                fields: [
                                    {
                                        label: 'Payment Date',
                                        fieldname: 'payment_date',
                                        fieldtype: 'Date',
                                        default : "Today",
                                    },
                                    // {
									// 	fieldtype: 'Column Break',
									// 	fieldname: 'column_break_1',
									// 	label: null
									// },
                                    {
                                        label: 'Naming Series',
                                        fieldname: 'naming_series',
                                        fieldtype: 'Select',   
                                        options: []            
                                    }
                                ],
                                size: 'small',
                                primary_action_label: 'Submit',
                                primary_action(values) {
                                    frappe.confirm('Create and Submit Journal Entry?',() => {
                                        frappe.call({
                                            method: 'submit_bank_entries',
                                            doc:frm.doc,
                                            args :{
                                                date : values.payment_date,
                                                f_series : values.naming_series
                                            },
                                            freeze: true,
                                            callback(res) {
                                                if (!res.exc) {
                                                    frappe.msgprint(__('Journal Entry Created Successfully'));
                                                    // frm.reload_doc();
                                                }
                                            }
                                        });
                                    });
                                    d.hide();
                                }
                            });
                            frappe.call({
                                method: 'get_series',
                                doc:frm.doc,
                                callback: function (r) {
                                    if (r.message) {
                                        d.set_df_property('naming_series','options',r.message);
                                    }
                                }
                            });
                            d.show();
                        },"Actions")
                    }
                }
            });
            frm.btn_hns("Actions");
        }
        setTimeout(() => {
            const actions_btn = $('.page-actions .inner-group-button[data-label="Actions"] > button');
            if (actions_btn.length) {
                actions_btn.css({
                    'background-color': '#000',
                    'color': '#fff',
                    'border-color': '#000'
                });
            }
        }, 300);
    },
    fetch_loan(frm) {
        if (!frm.doc.name) {
            frappe.msgprint("Please save the document before fetching loan data.");
            return;
        }

        frappe.call({
            method: "fetch_loan_detail",
            doc: frm.doc,
            freeze: true,
            freeze_message: __("Fetching loan data..."),
            callback: function (r) {
                if (!r.message) return;

                let data = r.message;
                // console.log("data",data)
                data.forEach(d => {
                    let row = frm.doc.items.find(x => x.employee === d.employee);
                    // console.log("d.employee",d.employee)
                    // console.log("x.employee",x.employee)
                    // console.log("row",row)
                    if (row) {
                        row.full_loan_amount = d.full_loan_amount;
                        // row.recovery_installment = d.recovery_installment;
                        row.recovery_plan = d.recovery_plan;
                        row.recovery_plan_date = d.recovery_plan_date;
                        frappe.model.set_value(row.doctype, row.name, 'recovery_installment', d.recovery_installment);
                    }
                });

                frm.refresh_field("items");
                frappe.msgprint("Loan data updated.");
            }
        });
    },
    // fetch_bonus_amt(frm) {
    //     if (!frm.doc.name) {
    //         frappe.msgprint("Please save the document before fetching loan data.");
    //         return;
    //     }

    //     frappe.call({
    //         method: "fetch_bonus_detail",
    //         doc: frm.doc,
    //         freeze: true,
    //         freeze_message: __("Fetching Bonus Data..."),
    //         callback: function (r) {
    //             if (!r.message) return;

    //             let data = r.message;
    //             // console.log("data",data)
    //             data.forEach(d => {
    //                 let row = frm.doc.items.find(x => x.employee === d.employee);
    //                 // console.log("d.employee",d.employee)
    //                 // console.log("x.employee",x.employee)
    //                 // console.log("row",row)
    //                 if (row) {
    //                     frappe.model.set_value(row.doctype, row.name, 'bonus', d.amount);
    //                 }
    //             });

    //             frm.refresh_field("items");
    //             frappe.msgprint("Loan Bonus updated.");
    //         }
    //     });
    // },
    onload_post_render: function (frm) 
    {
        update_dynamic_labels(frm);
    },
    before_save: function (frm) 
    {
        frm.doc.items.forEach(row => {
            // net_total_cal(frm, row.doctype, row.name);
            if (row.work_days === 0) 
            {
                frappe.throw(__('Row {0}: Work Day must be greater than 0. Currently: {1}', [row.idx, row.work_days]));
            }
            if (row.present === 0) 
            {
                frappe.throw(__('Row {0}: Present Day must be greater than 0. Currently: {1}', [row.idx, row.present]));
            }
        })
    },
    // validate:function(frm){
    //     frm.doc.items.forEach(row => {
    //         net_total_cal(frm, row.doctype, row.name);
    //     });
        
    // },
    date: function(frm) 
    {
        if (frm.doc.date)
        {
            let date = frappe.datetime.str_to_obj(frm.doc.date);

            let year = date.getFullYear();
            let month_number = ("0" + (date.getMonth() + 1)).slice(-2);
            let month_name = date.toLocaleString('default', { month: 'long' });

            frm.set_value('year', year.toString());
            frm.set_value('month', month_number);
            frm.set_value('month_name', month_name);
        }
        else
        {
            frm.set_value('year', "");
            frm.set_value('month', "");
            frm.set_value('month_name', "");   
        }
    },
    fetch_employee: async function(frm)
    {
        if(frm.doc.date)
        {
            pf_esi_calculation(frm);
        }
        
        if (frm.doc.items && frm.doc.items.length > 0) 
        {
            frappe.confirm('Are you sure you want to Fetch Employee?',
                () => fetch_emp(frm)
            );
        } 
        else 
        {
            fetch_emp(frm);
        }
    }
});

async function fetch_emp(frm)
{
    if(frm.doc.company)
    {
        if (!frm.doc.work_days) 
        {
            frappe.throw(__('Please fill in the Work Days field. It is mandatory.'));
        }

        let filter = {
            company: frm.doc.company,
            status: 'Active'
        };

        if (frm.doc.branch) 
        {
            filter.branch = frm.doc.branch;
        }

        if (frm.doc.department) 
        {
            filter.department = frm.doc.department;
        }

        if (frm.doc.shift) 
        {
            filter.default_shift = frm.doc.shift;
        }

        const param = frappe.boot['Doctype~Hns Manual Payroll~Set Filter in Payroll'];
        if (param) {
            (new Function("filter", "frm", param))(filter, frm);
        }

        frappe.boot["employee_list"] = frm.doc.items.map(item => item.employee);
        // console.log("employee_list",frappe.boot["employee_list"])
        frappe.dom.freeze(__("Fetching employees, please wait..."));
        // console.log("Line no 32 : ", filter)
        await frappe.db.get_list("Employee", {
            filters: filter,
            fields: ["name", "employee_name", "company", "custom_salary_type","custom_incentive_rate"],
            order_by: "name asc",
            limit:0

        }).then( async (emp_list) =>{
            if (emp_list) 
            {
                const existing_employees = frm.doc.items.map(item => item.employee);
                // console.log("line 140", existing_employees);
                
                for (const emp of emp_list) 
                {
                    if (existing_employees.includes(emp.name) || frappe.boot["employee_list"].includes(emp.name)) 
                    {
                        continue;
                    }

                    const s_assignment = await frappe.db.get_list("Salary Structure Assignment", {fields: ["base","salary_structure"], filters: {
                        employee: emp.name,
                        company: emp.company,
                        from_date: ["<=", frm.doc.date],
                        docstatus : 1
                    }, order_by: "creation desc", limit: 1}).then(records => {
                        return records
                    })
                    // console.log("line 47", s_assignment);    
                    if (s_assignment[0]?.base) 
                    {
                        let row = frm.add_child('items');
                        frappe.model.set_value(row.doctype, row.name, 'employee', emp.name);
                        frappe.model.set_value(row.doctype, row.name, 'employee_name', emp.employee_name);
                        frappe.model.set_value(row.doctype, row.name, 'incentive_rate', emp.custom_incentive_rate);
                        frappe.model.set_value(row.doctype, row.name, 'salary_type', emp.custom_salary_type);
                        frappe.model.set_value(row.doctype, row.name, 'basic', s_assignment[0]?.base);
                        frappe.model.set_value(row.doctype, row.name, 'basic', s_assignment[0]?.salary_structure);
                        frappe.model.set_value(row.doctype, row.name, 'work_days', frm.doc.work_days);
                        
                        await calculate_overtime(frm, emp.name, s_assignment[0]?.base, row);
                       
                        frappe.boot["employee_list"].push(emp.name);
                    }
                }
                frappe.dom.unfreeze();
                frm.refresh_field('items');
            }
        });
    }
}

async function calculate_overtime(frm, emp, s_assignment, row) {

    // 1️⃣ Per Day calculation
    let per_day = 0;
    if (frm.doc.work_days > 0) {
        // console.log("frm.doc.work_days",frm.doc.work_days)
        // console.log("s_assignment",s_assignment)
        per_day = s_assignment / frm.doc.work_days;
    }

    // 2️⃣ Get Employee Checkin (for shift)
    // console.log("emp",emp)
    let emp_checkin = await frappe.db.get_value("Employee", {
        name: emp,
    }, ["default_shift"]);
    // console.log("emp_checkin?.message?.default_shift",emp_checkin)
    if (!emp_checkin?.message?.default_shift) return;   // No shift found → stop
    
    // 3️⃣ Get shift details
    let shift_doc = await frappe.db.get_value("Shift Type", {
        name: emp_checkin.message.default_shift
    }, ["start_time", "end_time"]);
    
    if (!shift_doc?.message) return;

    let start = shift_doc.message.start_time;
    let end = shift_doc.message.end_time;
    if (!start || !end) return;

    // 4️⃣ Calculate total hours
    let start_cal = new Date("1970-01-01 " + start);
    let end_cal = new Date("1970-01-01 " + end);

    let diff_cal = start_cal - end_cal;
    let total_hours = Math.abs(diff_cal) / (1000 * 60 * 60);

    // 5️⃣ Per Hour calculation
    let per_hour = 0;
    if (per_day > 0) {
        per_hour = per_day / total_hours;
    }

    // 6️⃣ Backend Overtime API Call
    await frappe.call({
        method: "get_overtime_hours",
        doc: frm.doc,
        args: {
            employee_code: emp,
            month_no: frm.doc.month,
            year: frm.doc.year
        },
        callback: function (r) {
            // console.log("data",r.message)
            if (r.message && r.message.length > 0) {
                let data = r.message[0];
                let overtime_sal = per_hour * data.total_approved;

                // Set values in child row
                frappe.model.set_value(row.doctype, row.name, 'over_time', data.total_approved);
                frappe.model.set_value(row.doctype, row.name, 'over_time_amount', overtime_sal);
            }
        }
    });
}


frappe.ui.form.on('Hns Manual Payroll Item', {
	present: function(frm, cdt, cdn) 
    {
		const row = locals[cdt][cdn];
        if(row.present === 0)
        {
            frappe.throw(__('Row {0}: Present Day must be greater than 0.', [row.idx, row.present]));
        }
        set_present_amout_gross(frm, cdt, cdn);
        gross_salary_calculate(frm, cdt, cdn);
        net_total_cal(frm, cdt, cdn);
	},
    ptax: function(frm,cdt,cdn) 
    {
	    net_total_cal(frm, cdt, cdn);
	},
    over_time_amount: function(frm, cdt, cdn){
        set_present_amout_gross(frm, cdt, cdn);
        const row = locals[cdt][cdn];
        if(row.over_time_amount){
            let g_amt = row.gross_salary + row.over_time_amount
            frappe.model.set_value(row.doctype, row.name, 'gross', g_amt);
        }
        else{
            frappe.model.set_value(row.doctype, row.name, 'gross', row.gross_salary);
        }
        net_total_cal(frm, cdt, cdn);
    },
    gross_salary: function(frm, cdt, cdn)
    {
        // frm.trigger("over_time_amount");
        const row = locals[cdt][cdn];
        if(row.over_time_amount){
            let g_amt = row.gross_salary + row.over_time_amount
            frappe.model.set_value(row.doctype, row.name, 'gross', g_amt);
        }
        else{
            frappe.model.set_value(row.doctype, row.name, 'gross', row.gross_salary);
        }
        net_total_cal(frm, cdt, cdn);
    },
    work_days: function(frm, cdt, cdn) 
    {    
	    const row = locals[cdt][cdn];
        // console.log("row.work_days",row.work_days)
        if(row.work_days === 0)
        {
            frappe.throw(__('Row {0}: Work Day must be greater than 0.', [row.idx, row.work_days]));
        }
		set_present_amout_gross(frm, cdt, cdn);
        gross_salary_calculate(frm, cdt, cdn);
        net_total_cal(frm, cdt, cdn);
	},
    incentive_point: function(frm , cdt, cdn)
    {
        incetive_amt_cal(frm,cdt,cdn);
        gross_salary_calculate(frm, cdt, cdn);
        net_total_cal(frm, cdt, cdn);
    },
    incentive_rate: function(frm , cdt, cdn)
    {
        incetive_amt_cal(frm,cdt,cdn);
        gross_salary_calculate(frm, cdt, cdn);
        net_total_cal(frm, cdt, cdn);
    },
    incentive_amt: function(frm, cdt, cdn)
    {
        gross_incentive_amt_cal(frm, cdt, cdn);
    },
    present_amount: function(frm, cdt, cdn)
    {
        gross_incentive_amt_cal(frm, cdt, cdn);
    },
    pf: function(frm, cdt, cdn)
    {
        net_total_cal(frm, cdt, cdn);
    },
    esic: function(frm, cdt, cdn)
    {
        net_total_cal(frm, cdt, cdn);
    },
	tds: function(frm,cdt,cdn) 
    {
	    net_total_cal(frm, cdt, cdn);
	},
	additional_amt: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	additional_amt_2: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	additional_amt_3: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	additional_amt_4: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	additional_amt_5: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	deduction_amt: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	deduction_amt_2: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	deduction_amt_3: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	deduction_amt_4: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
	deduction_amt_5: function(frm,cdt,cdn)
    {
	    net_total_cal(frm, cdt, cdn);
	},
    items_delete: function(frm,cdt,cdn)
    {
        calculate_totals(frm)
    },
    recovery_installment: function(frm,cdt, cdn)
    {
        net_total_cal(frm, cdt, cdn);
    },
    deduction: function(frm,cdt, cdn)
    {
        net_total_cal(frm, cdt, cdn);
    },
    earning: function(frm,cdt, cdn)
    {
        net_total_cal(frm, cdt, cdn);
    },
    employee: function(frm, cdt, cdn)
    {
        const child = locals[cdt][cdn];
        frappe.db.get_list("Salary Structure Assignment", {
            fields: ["base","salary_structure"],
            filters: {
                employee: child.employee,
                company: frm.doc.company,
                docstatus: 1
            },
            limit: 1,
            order_by: "creation desc"
        }).then(r => {
            if (r && r.length > 0 && r[0].base) {
                frappe.model.set_value(cdt, cdn, "basic", r[0].base);
                frappe.model.set_value(cdt, cdn, "salary_structure", r[0].salary_structure);
                // console.log("r[0].base", r[0].base);
            } else {
                frappe.model.set_value(cdt, cdn, "basic", 0);
                frappe.model.set_value(cdt, cdn, "salary_structure", "");
            }
        });
    },
    form_render: function(frm, cdt, cdn) {
        let flag = frappe.boot["Doctype~Hns Manual Payroll~Earning Deduction Base On Salary Structure"].toLowerCase();
        if (flag && flag == 'true') 
        {
            let row = locals[cdt][cdn]
            let employee = row.employee;     
            let month = frm.doc.month;       
            let year = frm.doc.year;         

            if (!employee || !month || !year) return;

            frappe.call({
                method: "get_earning_deduction",
                doc: frm.doc,   
                args: {
                    employee: employee,
                    month: month,
                    year: year
                },
                callback: function(r) {
                    if (!r.message) return;

                    let earning = r.message.earning || [];
                    let deduction = r.message.deduction || [];

                    // console.log("Earning", earning);
                    // console.log("Deduction", deduction);
                    // let earning_text = "";
                    // earning.forEach(row => {
                    //     earning_text += `${row.component} : ${row.amount}\n`;
                    // });
                    // let deduction_text = "";
                    // deduction.forEach(row => {
                    //     deduction_text += `${row.component} : ${row.amount}\n`;
                    // });
                    // console.log("Formatted Earning:", earning_text);
                    // console.log("Formatted Deduction:", deduction_text);
                    // frappe.model.set_value(cdt, cdn, "earning_html", earning_text.trim());
                    // frappe.model.set_value(cdt, cdn, "deduction_html", deduction_text.trim());
                    // frm.refresh_field('items');

                    let earning_html = `
                        <b>Earning</b>
                        <style>.table.table-bordered, .table.table-bordered th, .table.table-bordered td {border:1px solid #444!important;}</style>
                        <table class="table table-bordered">
                            <tr>
                                <th>Component</th>
                                <th>Amount</th>
                            </tr>
                    `;

                    let total_e = 0;

                    earning.forEach(er => {
                        total_e += er.amount;
                        earning_html += `
                            <tr>
                                <td>${er.component}</td>
                                <td>${er.amount}</td>
                            </tr>
                        `;
                    });

                    earning_html += `
                        <tr>
                            <th>Total</th>
                            <th>${total_e}</th>
                        </tr>
                        </table>
                    `;

                    let deduction_html = `
                        <b>Deduction</b>
                        <style>.table.table-bordered, .table.table-bordered th, .table.table-bordered td {border:1px solid #444!important;}</style>
                        <table class="table table-bordered">
                            <tr>
                                <th>Component</th>
                                <th>Amount</th>
                            </tr>
                    `;

                    let total_d = 0;

                    deduction.forEach(dr => {
                        total_d += dr.amount;
                        deduction_html += `
                            <tr>
                                <td>${dr.component}</td>
                                <td>${dr.amount}</td>
                            </tr>
                        `;
                    });

                    deduction_html += `
                        <tr>
                            <th>Total</th>
                            <th>${total_d}</th>
                        </tr>
                        </table>
                    `;
                    // console.log("earning_html", earning_html);
                    // console.log("deduction_html", deduction_html);
                    const grid_row = frm.fields_dict["items"].grid.grid_rows_by_docname[cdn];
                    grid_row.grid_form.fields_dict["earning_html"].$wrapper.html(earning_html)
                    grid_row.grid_form.fields_dict["deduction_html"].$wrapper.html(deduction_html)
                    // frappe.model.set_value(cdt, cdn, "earning", total_e);
                    // frappe.model.set_value(cdt, cdn, "deduction", total_d);
                }
            });
        }
    }
});

function set_present_amout_gross(frm, cdt, cdn)
{
    let row = locals[cdt][cdn];
    if(row.present && row.basic && frm.doc.work_days && row.salary_type == "Monthly")
    {
        const p_amt_cal = Math.round((row.basic/row.work_days) * row.present);
        if(p_amt_cal)
        {
            frappe.model.set_value(cdt, cdn, "present_amount", p_amt_cal);
            frappe.model.set_value(cdt, cdn, "gross_salary", p_amt_cal);
        }
    }
    else if(row.present && row.basic && frm.doc.work_days && row.salary_type == "Daily")
    {
        const p_amt_cal = Math.round(row.basic * row.present);
        if(p_amt_cal)
        {
            frappe.model.set_value(cdt, cdn, "present_amount", p_amt_cal);
            frappe.model.set_value(cdt, cdn, "gross_salary", p_amt_cal);
        }
    }
}

function incetive_amt_cal(frm, cdt, cdn)
{
    const child = locals[cdt][cdn];
    const incentive_point = child.incentive_point || 0;
    const incentive_rate = child.incentive_rate || 0
    if(incentive_point && incentive_rate)
    {
        tot_amt = incentive_point * incentive_rate;
        frappe.model.set_value(cdt, cdn, "incentive_amt", tot_amt);
    }
    else
    {
        frappe.model.set_value(cdt, cdn, "incentive_amt", 0.00);
    }
}

function gross_incentive_amt_cal(frm, cdt, cdn)
{
    const child = locals[cdt][cdn];
    const present_amount = child.present_amount || 0;
    const incentive_amt = child.incentive_amt || 0;
    if(present_amount && incentive_amt)
    {
        var g_amt = (present_amount + incentive_amt);
        frappe.model.set_value(cdt, cdn, "gross", g_amt);
    }
    else
    {
        var g_amt = (present_amount - incentive_amt)
        frappe.model.set_value(cdt, cdn, "gross", g_amt);
    }
}

async function gross_salary_calculate(frm, cdt, cdn)
{   
    let flag = frappe.boot["Doctype~Hns Manual Payroll~Earning Deduction Base On Salary Structure"].toLowerCase();
    // console.log("Final Flag:", flag);
    var grid = frm.fields_dict['items'].grid;

    if (flag == 'false') {
        let row = locals[cdt][cdn];
        frappe.db.get_value("Employee", row.employee, ['allow_pf', 'custom_pf_basic', 'custom_allow_ptax', 'custom_allow_esi']).then(async emp_data =>{
            let pf_calculation = 0;
            let esic_cal = 0;

            pf_per_sal = frappe.boot["pf_per_salary"];
            esi_per_salary = frappe.boot["esi_per_salary"];
            earning_salary =  frappe.boot["earning_salary"];
            basic_salary = frappe.boot["basic_salary"];
            amount =frappe.boot["amount"];

            if(pf_per_sal && emp_data.message.allow_pf === 1 && emp_data.message.custom_pf_basic > 0)
            {
                const pf_base = Math.round((row.present_amount * emp_data.message.custom_pf_basic) / 100);
                // console.log("Line no 610 : ", pf_base)
                pf_calculation = Math.round((pf_base * pf_per_sal) / 100);
                // console.log("Line no 612 : ", pf_calculation)
                if (pf_calculation > 1800)
                {
                    pf_calculation = 1800;
                }
            }
            else if(pf_per_sal && emp_data.message.allow_pf === 1)
            {
                const pf_base = Math.round((row.present_amount * 55) / 100);
                // console.log("Line no 621 : ", pf_base)
                pf_calculation = Math.round((pf_base * pf_per_sal) / 100);
                // console.log("Line no 612 : ", pf_calculation)
                if (pf_calculation > 1800)
                {
                    pf_calculation = 1800;
                }
            }

            await frappe.model.set_value(cdt, cdn, "pf", pf_calculation);
            // console.log("esi_per_salary",esi_per_salary)
            // console.log("custom_allow_esi",emp_data.message.custom_allow_esi)
            // console.log("earning_salary",earning_salary)
            // console.log("gross",row.gross)
            // console.log("amount",amount)

            if(esi_per_salary && emp_data.message.custom_allow_esi == 1 && earning_salary == 1 &&  row.gross <= amount)
            {
                
                esic_cal = Math.round((row.gross * esi_per_salary) / 100);
                // console.log("line 794",esic_cal)
            }
            else if(esi_per_salary && emp_data.message.custom_allow_esi == 1 && basic_salary == 1 &&  row.basic <= amount )
            {   
                esic_cal = Math.round((row.basic * esi_per_salary) / 100);
                // console.log("line 799",esic_cal)
            }

            await frappe.model.set_value(cdt, cdn, "esic", esic_cal);
            
            if(emp_data.message.custom_allow_ptax === 1)
            {
                await frappe.db.get_list("Hns Professional Tax", {
                    fields: ["prof_tax_amount"],
                    filters: { salary: ["<=", row.gross] },
                    order_by: "salary desc",
                    limit: 1
                }).then(records => {
                    if (records.length > 0) 
                    {
                        // console.log(records[0].prof_tax_amount);
                        frappe.model.set_value(cdt, cdn, "ptax", records[0].prof_tax_amount);
                    }
                });
            }
        });
    }
}

async function net_total_cal(frm, cdt, cdn)
{
    // console.log("line 826")
    const row = locals[cdt][cdn];
    let flag = frappe.boot["Doctype~Hns Manual Payroll~Earning Deduction Base On Salary Structure"].toLowerCase();
    // console.log("Final Flag:", flag);
    var grid = frm.fields_dict['items'].grid;

    if (flag && flag == 'true') 
    {
        // console.log("line 833")
        let net_salary = Math.round(row.over_time_amount + row.incentive_amt);
        // Deduct values
        ["deduction", "recovery_installment", "deduction_amt", "deduction_amt_2", "deduction_amt_3", "deduction_amt_4", "deduction_amt_5"]
            .forEach(field => {
                if (row[field]) net_salary -= row[field];
            });

        // Add values
        ["earning", "additional_amt", "additional_amt_2", "additional_amt_3", "additional_amt_4", "additional_amt_5"]
            .forEach(field => {
                if (row[field]) net_salary += row[field];
            });
        
        // console.log("line 835",net_salary)
        await frappe.model.set_value(cdt, cdn, "net_salary", flt(net_salary));
        frm.fields_dict["items"].grid.grid_rows_by_docname[cdn].refresh_field("net_salary");
        // console.log("Line no 538 : ", row.net_salary);
        calculate_totals(frm);
    }
    else{
        if (row.gross)
        {
    
            let net_salary = Math.round(row.gross - row.pf - row.esic);
    
            // Deduct values
            ["tds", "ptax", "recovery_installment", "deduction_amt", "deduction_amt_2", "deduction_amt_3", "deduction_amt_4", "deduction_amt_5"]
                .forEach(field => {
                    if (row[field]) net_salary -= row[field];
                });
    
            // Add values
            ["additional_amt", "additional_amt_2", "additional_amt_3", "additional_amt_4", "additional_amt_5"]
                .forEach(field => {
                    if (row[field]) net_salary += row[field];
                });
    
            // console.log("Line no 534 : ", net_salary);
            await frappe.model.set_value(cdt, cdn, "net_salary", flt(net_salary));
    
            // frm.fields_dict["items"].grid.grid_rows_by_docname[cdn].refresh_field("net_salary");
            // console.log("Line no 538 : ", row.net_salary);
            calculate_totals(frm);
        }
    }
}

function calculate_totals(frm) 
{
    let totals = frm.doc.items.reduce((acc, item) => {
        acc.gross_total += item.gross || 0;
        acc.net_toatl += item.net_salary || 0;
        acc.pf_total += item.pf || 0;
        acc.esic_total += item.esic || 0;
        acc.ptax_total += item.ptax || 0;
        acc.tds_total += item.tds || 0;
        acc.additional_total += item.additional_amt || 0;
        acc.deduction_total += item.deduction_amt || 0;
        return acc;
    }, { gross_total: 0, net_toatl: 0, pf_total: 0, esic_total: 0, ptax_total: 0, tds_total: 0, additional_total: 0, deduction_total: 0 });
    
    frm.set_value({
        total_gross: totals.gross_total,
        total_net_salary: totals.net_toatl,
        total_pf: totals.pf_total,
        total_esic: totals.esic_total,
        total_ptax: totals.ptax_total,
        total_tds: totals.tds_total,
        total_additional_amt: totals.additional_total,
        total_deduction_amt: totals.deduction_total
    });
    frm.refresh_field(["total_gross", "total_net_salary", "total_pf", "total_esic", "total_ptax", "total_tds", "total_additional_amt", "total_deduction_amt"]);
}

function update_dynamic_labels(frm) 
{
    frappe.db.get_list("Salary Component", {
        filters: { "custom_manual_payroll_field": ["!=", ""] },
        fields: ["name", "custom_manual_payroll_field"]
    }).then(salary_components => {
        const fieldname_map = {
            "TDS": "tds",
            "Additional 1": "additional_amt",
            "Additional 2": "additional_amt_2",
            "Additional 3": "additional_amt_3",
            "Additional 4": "additional_amt_4",
            "Additional 5": "additional_amt_5",
            "Deduction 1": "deduction_amt",
            "Deduction 2": "deduction_amt_2",
            "Deduction 3": "deduction_amt_3",
            "Deduction 4": "deduction_amt_4",
            "Deduction 5": "deduction_amt_5"
        };

        const grid = frm.fields_dict['items'].grid;

        salary_components.forEach(component => {
            let fieldname = fieldname_map[component.custom_manual_payroll_field];
            if (!fieldname) return;
            
            let meta_df = frappe.meta.get_docfield("Hns Manual Payroll Item", fieldname);
            if (meta_df) meta_df.label = component.name;

            if (grid.fields_map[fieldname]) 
            {
                grid.fields_map[fieldname].label = component.name;
            }

            frm.fields_dict['items'].grid.fields_map[fieldname].label = component.name;
			grid.fields_map[fieldname].label = component.name;
			grid.visible_columns = undefined;
			grid.setup_visible_columns();
			
			grid.header_row.wrapper.remove();
			delete grid.header_row;
			grid.make_head();

            let column = grid.datatable?.columns?.find(col => col.df?.fieldname === fieldname);
            if (column) 
            {
                column.df.label = component.name;
            }
        });

        frappe.model.user_settings.save(frm.doc.doctype, "GridView", null).then((r) => {
			frappe.model.user_settings[frm.doc.doctype] = r.message || r;
			grid.reset_grid();
		});

        grid.refresh();
    });
}
 // #-------------------------------------- 23-06-2025 Rajeev Dev End -------------------------------------------#

// #-----------------------------------Rajeev Dev End Hns Mannual Payroll------------------------------------------------------------------------#

async function pf_esi_calculation(frm)
{
    await frappe.db.get_list("Hns PF Master", {
        fields: ["employee_pf_per_salary"],
        filters: { effective_date: ["<=",frm.doc.date] },
        order_by: "effective_date desc",
        limit: 1
    }).then(records => {
        if (records.length > 0) 
        {
            // console.log("Line no 789 : ",records[0].employee_pf_per_salary);
            frappe.boot["pf_per_salary"] = records[0].employee_pf_per_salary;
        }
    });

    await frappe.db.get_list("Hns ESI Master", {
        fields: ["amount", "employee_esi_per_salary", "earning_salary", "basic_salary"],
        filters: { effective_date: ["<=",frm.doc.date] },
        order_by: "effective_date desc",
        limit: 1
    }).then(records => {
        if (records.length > 0) 
        {
            // console.log(records[0].employee_esi_per_salary);
            frappe.boot["esi_per_salary"] = records[0].employee_esi_per_salary;
            frappe.boot["earning_salary"] = records[0].earning_salary;
            frappe.boot["basic_salary"] = records[0].basic_salary;
            frappe.boot["amount"] = records[0].amount;
        }
    });
}