# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import cint, cstr, getdate
from frappe.query_builder.functions import Count, Extract, Sum

def execute(filters=None):
	columns = get_columns(filters)
	conditions = get_conditions(filters)
	data = get_data(conditions, filters)
	return columns, data


def get_columns(filters):
	columns=[
		{
			"label" : _("Employee No."),
			"fieldname" : "emp_no",
			"fieldtype" : "Data",
			"width" : 150,
		},
		{
			"label" : _("Name"),
			"fieldname" : "emp_name",
			"fieldtype" : "Data",
			"width" : 200,
		},
		{
			"label" : _("Department"),
			"fieldname" : "dept",
			"fieldtype" : "Data",
			"width" : 150,
		},
		{
			"label" : _("Payment Mode"),
			"fieldname" : "payment_mode",
			"fieldtype" : "Data",
			"width" : 150,
		},
		{
			"label" : _("Bank"),
			"fieldname" : "bank",
			"fieldtype" : "Data",
			"width" : 100,
		},
		{
			"label" : _("IFSC Code"),
			"fieldname" : "ifsc",
			"fieldtype" : "Data",
			"width" : 150,
		},
		{
			"label" : _("Bank Account No."),
			"fieldname" : "account_no",
			"fieldtype" : "Data",
			"width" : 150,
		},
		{
			"label" : _("Payment For"),
			"fieldname" : "payment_for",
			"fieldtype" : "Data",
			"width" : 150,
		},
		{
			"label" : _("Amount"),
			"fieldname" : "amount",
			"fieldtype" : "Data",
			"width" : 150,
		},	
	]

	return columns

@frappe.whitelist()
def get_years() -> str:
	"""Returns all the years for which employee records exist"""
	salary = frappe.qb.DocType('Salary Slip')
	year_list = (
		frappe.qb.from_(salary)
		.select(Extract("year", salary.posting_date).as_("year"))
		.distinct()
	).run(as_dict=True)

	if year_list:
		year_list.sort(key=lambda d: d.year, reverse=True)
	else:
		year_list = [frappe._dict({"year": getdate().year})]

	return "\n".join(cstr(entry.year) for entry in year_list)

def get_conditions(filters):
	conditions=""

	if filters.get("month") != "0":
		conditions += " and MONTH(a.posting_date) = %(month)s"
	
	if filters.get("year") != "Select Year":
			conditions +=" and YEAR(a.posting_date) = %(year)s"

	if filters.get("employee"):
		conditions += " and a.employee = %(employee)s"

	return conditions

def get_data(conditions, filters):
	data=frappe.db.sql(
		"""
		SELECT 'Salary' as payment_for,
			a.employee as emp_no,
			a.employee_name as emp_name,
			a.department as dept,
			a.mode_of_payment as payment_mode,
			a.bank_name as bank,
			b.ifsc_code as ifsc,
			a.bank_account_no as account_no,
			a.base_rounded_total as amount
		FROM `tabSalary Slip` as a
		LEFT JOIN `tabEmployee` as b on a.employee = b.employee
		WHERE 1=1
		{conditions}
		""".format(conditions=conditions),
			filters,
			as_dict=1
	)

	return data
