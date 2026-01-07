# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from datetime import datetime 
import frappe
from frappe.model.document import Document
from frappe.utils.data import flt, get_first_day, get_last_day,getdate


class HnsEarningandDeduction(Document):
    pass
	# def before_save(self):
	# 	base_salary = 0

	# 	updated_fields = {}

	# 	employee = self.employee
	# 	date =  self.date
	# 	company = self.company
	# 	def_precision = frappe.get_precision(
	# 		"Salary Detail", "amount"
	# 	) if frappe.get_precision("Salary Detail", "amount") > 0 else frappe.get_precision("System Settings", "currency_precision")

	# 	employee_details = frappe.db.get_value("Employee", {
	# 		'name': employee
	# 		}, ["allow_pf", "pf_calculation" ,"gender"], as_dict=1)

	# 	assign_structure = frappe.get_all("Salary Structure Assignment",filters={
	# 		"employee":employee,"docstatus":1, "from_date":("<", date)
	# 	},fields=[
	# 		"salary_structure","base"
	# 	],order_by="from_date desc",limit=1)

	# 	base_salary = assign_structure[0].base
  
	# 	base_date = datetime.strptime(str(date), "%Y-%m-%d")
	# 	print("Line no 79 : ", base_date)
	# 	salary_month = base_date.month
	# 	from_date = get_first_day(base_date)
	# 	print("Line no 81 : ", from_date)
	# 	to_date = get_last_day(base_date)
	# 	print("Line no 81 : ", to_date)

	# 	emp_sql = f"""
	# 		SELECT employee_code,COUNT(*) AS present_days
	# 		FROM `tabHns Employee Checkin Summary`
	# 		WHERE log_type = 'Present'
	# 		AND date BETWEEN '{from_date}' AND '{to_date}'
	# 		AND employee_code = '{employee}'
	# 		GROUP BY employee_code
	# 	"""
	# 	print("Line no 92 : ", emp_sql)
	# 	res = frappe.db.sql(emp_sql, as_dict=True)
	# 	payment_days = res[0].get("present_days") if res else 0	
	# 	print("line 53",payment_days)
	# 	replacements = {
	# 		"B": flt(base_salary, def_precision),
	# 		"base": flt(base_salary, def_precision),
	# 		"payment_days": flt(payment_days, def_precision),
	# 		"total_working_days": flt(self.work_days, def_precision),
	# 		"allow_pf": int(employee_details.get('allow_pf') or 0),
	# 		"gender": f"'{employee_details.get('gender')}'",
	# 		"pf_calculation": f"'{employee_details.get('pf_calculation')}'",
	# 		"salary_month": salary_month,
	# 		# "start_date":self.date,
	# 		"getdate(start_date).month" : self.month
	# 	}



	# 	for i in self.details:

	# 		earning_query = f"""
	# 			SELECT sd.abbr, sd.salary_component as component, 
	# 				ssa.base as base, sd.formula  
	# 			FROM `tabSalary Structure Assignment` AS ssa
	# 			LEFT JOIN `tabSalary Detail` AS sd 
	# 				ON ssa.salary_structure = sd.parent
	# 			WHERE ssa.employee = '{employee}'
	# 			AND ssa.company = '{company}'
	# 			AND sd.salary_component = '{i.component}'
	# 		"""
	# 		print("line 74",earning_query)
	# 		earning_sql = frappe.db.sql(earning_query, as_dict=1)
	# 		print("line 76",earning_sql)
	# 		if not earning_sql:
	# 			continue

	# 		print("=== RAW FORMULA FROM DB ===")
	# 		print(earning_sql[0].formula)
	# 		formula = earning_sql[0].formula.replace("\n", " ").replace("\r", " ")
	# 		print("line 89 ",formula)
	# 		updated_formula = formula
	# 		for old_field, new_field in replacements.items():
	# 			updated_formula = updated_formula.replace(old_field, str(new_field))
	# 		print("=== AFTER REPLACEMENT ===")
	# 		print(updated_formula)

	# 		try:
	# 			max_value = flt(eval(updated_formula), def_precision)
	# 			updated_fields[i.abbr] = max_value
	# 			i.amount = max_value

	# 		except Exception as e:
	# 			frappe.throw(f"""
	# 			Formula Failed for: {i.abbr}
	# 			Formula After Replace: {updated_formula}
	# 			Error: {str(e)}
	# 			""")

