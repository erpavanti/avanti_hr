// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns OT Request', {
	onload(frm) {
        erpnext.hide_company(frm);
    },
	refresh(frm) {
		load_employees(frm)
	},
	company(frm) {
		load_employees(frm)
	},
	department(frm) {
		load_employees(frm)
	},
	branch(frm) {
		load_employees(frm)
	},
	add_employees(frm) {
		const marked_employees = frm.employees_multicheck.get_checked_options();
		if(marked_employees){
			marked_employees.forEach(function (emp){
				const existingRow = frm.doc.selected_employees.find(employee => employee.employee_code == emp)
				if(!existingRow){
					let child = frm.add_child("selected_employees");
					child.employee_code = emp
					frappe.model.get_value("Employee",{"name":emp},["name","employee_name"],function(e){
						child.employee_name = e.employee_name
					})
					child.overtime_hours = frm.doc.overtime_hours
					child.posting_date = frm.doc.date
				}
		    })
			frm.fields_dict['selected_employees'].grid.reset_grid();
			// frm.refresh_field("selected_employees")
			load_employees(frm)
		}
	},
	overtime_hours(frm) {
		frm.doc.selected_employees.forEach(function (row){
			row.overtime_hours = frm.doc.overtime_hours
		})
		frm.refresh_field("selected_employees")
	},
	approved_overtime_hours(frm) {
		frm.doc.selected_employees.forEach(function (row){
			row.approved_overtime_hours = frm.doc.approved_overtime_hours
		})
		frm.refresh_field("selected_employees")
	},
	before_save(frm) {
		if(frm.doc.overtime_hours <= 0){
			frappe.throw("Requested Overtime Hours Can't be Zero !!")
		}
	}
})

frappe.ui.form.on('Hns Request Details', {
	selected_employees_remove(frm) {
		load_employees(frm)		
	}
})

function load_employees(frm){
	console.log("line 66")
	if (!frm.doc.date) return;
	if (frm.doc.docstatus != 0) return;
	frappe
		.call({
			method: "hns_hr.hns_hr.doctype.hns_ot_request.hns_ot_request.get_employees",
			args: {
				company: frm.doc.company,
				selected_employees: frm.doc.selected_employees,
				department: frm.doc.department,
				branch: frm.doc.branch,
			},
		})
		.then((r) => {
			if(r.message){
				frm.set_query("employee_code", "selected_employees", function () {
					return {
						query: "hns_hr.hns_hr.doctype.hns_ot_request.hns_ot_request.get_filtered_employees",
						filters: {
							company: frm.doc.company,
							// selected_employees: selected_employees,
							department: frm.doc.department,
							branch: frm.doc.branch
						},
					};
				})
				show_unmarked_employees(frm, r.message)
			}
		})
}

function show_unmarked_employees(frm, unmarked_employees){
	const $wrapper = frm.get_field("employees_html").$wrapper;
	$wrapper.empty();
	const employee_wrapper = $(`<div class="employee_wrapper">`).appendTo($wrapper);

	frm.employees_multicheck = frappe.ui.form.make_control({
		parent: employee_wrapper,
		df: {
			fieldname: "employees_multicheck",
			fieldtype: "MultiCheck",
			select_all: true,
			columns: 3,
			get_data: () => {
				return unmarked_employees.map((employee) => {
					return {
						label: `${employee.name} : ${employee.employee_name}`,
						value: employee.name,
						checked: 0,
					};
				});
			},
		},
		render_input: true,
	});

	frm.employees_multicheck.refresh_input();
}