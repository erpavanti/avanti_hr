# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
import json
from frappe.model.document import Document
from erpnext.controllers.queries import get_fields

class HnsOTRequest(Document):
	def before_save(doc):
		if len(doc.selected_employees)==0:
			frappe.throw("Please Select Employees for Overtime Request")
		else:
			for record in doc.selected_employees:
				ot_request_filter = {
					'docstatus' : 1,
					'employee_code' : record.employee_code,
					'posting_date' : doc.date,
					'parent' : ['!=', doc.name]
				}
				if frappe.db.exists(record.doctype, ot_request_filter):
					duplicate_entry = frappe.db.get_value(record.doctype, ot_request_filter, "parent")
					frappe.throw(f"Duplicate Entry Found as <b>{duplicate_entry}</b> for Employee : <b>{record.employee_name}</b>")

				checkin_summary_filter = {
					"employee_code" : record.employee_code,
					"date" : doc.date
				}
				if frappe.db.exists("Hns Employee Checkin Summary",checkin_summary_filter):
					summary_entry = frappe.db.get_value("Hns Employee Checkin Summary",checkin_summary_filter, [
						'overtime_hours', 'actual_overtime_hours',
					], as_dict=1)
					record.overtime_hours = record.overtime_hours if record.overtime_hours else doc.overtime_hours
					record.actual_overtime_hours = summary_entry.actual_overtime_hours
				else:
					summary_entry = frappe.new_doc("Hns Employee Checkin Summary")
					summary_entry.employee_code = record.employee_code
					summary_entry.date = doc.date
					summary_entry.based_on_hns_standard = 1
					summary_entry.save()
					record.overtime_hours = record.overtime_hours if record.overtime_hours else doc.overtime_hours
					record.actual_overtime_hours = summary_entry.actual_overtime_hours

	def before_submit(doc):
		for employee in doc.selected_employees:
			if employee.approved_overtime_hours <= 0:
				frappe.throw(f"Row {employee.idx} : Please Add Approved Overtime Hours For Employee : <b>{employee.employee_name}</b>")
			elif round(employee.approved_overtime_hours,2) > round(employee.actual_overtime_hours,2):
				frappe.throw(f"Row {employee.idx} : Approved Overtime Hours Can't be more than Actual Overtime Hours")

	def on_submit(doc):
		for employee in doc.selected_employees:
			checkin_summary_filter = {
				"employee_code" : employee.employee_code,
				"date" : doc.date
			}
			if not frappe.db.exists("Hns Employee Checkin Summary",checkin_summary_filter):
				summary_entry = frappe.new_doc("Hns Employee Checkin Summary")
				summary_entry.employee_code = employee.employee_code
				summary_entry.date = doc.date
				summary_entry.based_on_hns_standard = 1
				summary_entry.save()
			else:
				frappe.db.set_value("Hns Employee Checkin Summary",checkin_summary_filter, 'overtime_hours', employee.overtime_hours, update_modified=False)
				frappe.db.set_value("Hns Employee Checkin Summary",checkin_summary_filter, 'approved_overtime_hours', employee.approved_overtime_hours, update_modified=False)

	def on_cancel(doc):
		for employee in doc.selected_employees:
			checkin_summary_filter = {
				"employee_code" : employee.employee_code,
				"date" : doc.date
			}
			if frappe.db.exists("Hns Employee Checkin Summary",checkin_summary_filter):
				frappe.db.set_value("Hns Employee Checkin Summary",checkin_summary_filter, 'overtime_hours', 0, update_modified=False)
				frappe.db.set_value("Hns Employee Checkin Summary",checkin_summary_filter, 'approved_overtime_hours', 0, update_modified=False)
			
@frappe.whitelist()
def get_employees(company, selected_employees=[], department=None, branch=None):
	marked_employees = []
	child = json.loads(selected_employees)
	if child:
		for e in child:
			marked_employees.append(e.get('employee_code'))

	if company:
		employee_filter = {
			'company' : company,
			'status' : "Active"
		}
		if marked_employees:
			employee_filter['name'] = ['not in', tuple(marked_employees)]
		if department:
			employee_filter['department'] = department
		if branch:
			employee_filter['branch'] = branch
		employee_list = frappe.get_all("Employee",employee_filter, ["name","employee_name"], order_by="name asc")
		return employee_list
	
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_filtered_employees(doctype, txt, searchfield, start, page_len, filters):
	fields = get_fields(doctype, ["name"])

	searchfields = frappe.get_meta(doctype).get_search_fields()
	searchfields = " or ".join(field + """ like {txt} """.format(txt=frappe.db.escape(f"%{txt}%")) for field in searchfields)

	marked_employees = []
	query = """SELECT name, {fields}
			FROM `tabEmployee`
			WHERE ({searchfields} or name like {txt})""".format(
				txt=frappe.db.escape(f"%{txt}%"),
				**{
					"fields": ", ".join(fields),
	   				"searchfields": searchfields,
				}
			)
	
	if filters.get("company"):
		query += " and company = {company_flt}".format(company_flt=frappe.db.escape(filters.get("company")))

		child = filters.get("selected_employees")
		if child:
			for e in child:
				marked_employees.append(e.get('employee_code'))
		
		if marked_employees:
			query += " and name not in {marked_employees}".format(marked_employees=frappe.db.escape(tuple(marked_employees)))
			
		if filters.get("department"):
			query += " and department = {department_flt}".format(department_flt=frappe.db.escape(filters.get("department")))
		if filters.get("branch"):
			query += " and branch = {branch_flt}".format(branch_flt=frappe.db.escape(filters.get("branch")))

	return frappe.db.sql(query, filters)