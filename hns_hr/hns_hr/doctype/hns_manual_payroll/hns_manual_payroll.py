# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.sessions import datetime
from frappe.utils import get_first_day, get_last_day
from erpnext.accounts.party import get_party_account
from frappe.utils.data import flt, getdate, in_words
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
import calendar

class HnsManualPayroll(Document):
	@frappe.whitelist()
	def get_series(self):
		return frappe.get_meta("Journal Entry").get_field("naming_series").options

	@frappe.whitelist()
	def fetch_loan_detail(self):
		month_str = self.date
		if not month_str:
			frappe.throw("Month not selected in Hns Manual Payroll.")
   
		month_date = frappe.utils.getdate(month_str)
		month_start = frappe.utils.get_first_day(month_date)
		month_end = frappe.utils.get_last_day(month_date)
  
		# print("Line no 27 : ", month_date)
		# print("Line no 28 : ", month_start)
		# print("Line no 29 : ", month_end)

		employee_list = [d.employee for d in self.items if d.employee]
		# print("Line no 32 : ", employee_list)
  
		loan_records = frappe.get_all(
			"Hns Loan Master",
			filters={"employee": ["in", employee_list], "docstatus": 1},
			fields=["name", "employee", "full_loan_amount", "recovery_installment"]
		)
		# print("Line no 39 : ", loan_records)

		final_data = []
  
		for loan in loan_records:
			recovery = frappe.get_all(
				"Hns Recovery Plan",
				filters={
					"reference_doctype": "Hns Loan Master",
					"reference_doctype": loan.name,
					"date": ["between", [month_start, month_end]],
					"status": "Active"
				},
				fields=["name", "date", "status","installment_amount"],
				limit=1
			)
			# print("Line no 54 : ", recovery)

			recovery = recovery[0] if recovery else None

			final_data.append({
				"employee": loan.employee,
				"full_loan_amount": loan.full_loan_amount,
				# "recovery_installment": loan.recovery_installment,
				"recovery_installment": recovery.installment_amount if recovery else "",
				"recovery_plan": recovery.name if recovery else "",
				"recovery_plan_date": recovery.date if recovery else ""
			})
		# print("Line no 58 : ", final_data)
		return final_data

	def validate(self):
		if self.items and len(self.items) > 0 :
			for row in self.items :
				if row.employee :
					query = f"""
							select t1.name ,t2.employee from `tabHns Manual Payroll` as t1
							left join `tabHns Manual Payroll Item` as t2 on t1.name = t2.parent
							where 1=1
							and t1.docstatus = 1
							and t1.month = {self.month}
							and t2.employee = '{row.employee}'
							"""
					result = frappe.db.sql(query,as_dict=True)
					if result:
						frappe.throw(
							f"<b>Duplicate entry</b>: Payroll already exists for employee <b>{row.employee} in {self.month_name}</b>"
						)
	# @frappe.whitelist()
	# def fetch_bonus_detail(self):
	# 	month_str = self.date
	# 	if not month_str:
	# 		frappe.throw("Month not selected in Hns Manual Payroll.")
   
	# 	month_date = frappe.utils.getdate(month_str)
	# 	month_start = frappe.utils.get_first_day(month_date)
	# 	month_end = frappe.utils.get_last_day(month_date)
  
	# 	# print("Line no 27 : ", month_date)
	# 	# print("Line no 28 : ", month_start)
	# 	# print("Line no 29 : ", month_end)

	# 	employee_list = [d.employee for d in self.items if d.employee]
	# 	# print("Line no 32 : ", employee_list)
  
	# 	bonus_records = frappe.get_all(
	# 		"Additional Salary",
	# 		filters={"employee": ["in", employee_list], "docstatus": 1, "payroll_date" : ["between", month_start ,"and" ,month_end], "salary_component" : "Bonus"},
	# 		fields=["name", "employee", "amount"]
	# 	)
	@frappe.whitelist()
	def hns_employee_check(self):
		doc = frappe.get_doc(self)
		if not doc.get("date"):
			frappe.throw("Date is required.")
  
		base_date = datetime.strptime(str(doc.date), "%Y-%m-%d")
		# print("Line no 79 : ", base_date)
		from_date = get_first_day(base_date)
		# print("Line no 81 : ", from_date)
		to_date = get_last_day(base_date)
		# print("Line no 81 : ", to_date)

		emp_sql = f"""
			SELECT employee_code,COUNT(*) AS present_days
			FROM `tabHns Employee Checkin Summary`
			WHERE log_type = 'Present'
			AND date BETWEEN '{from_date}' AND '{to_date}'
			GROUP BY employee_code
		"""
		# print("Line no 92 : ", emp_sql)
		res = frappe.db.sql(emp_sql, as_dict=True)
		# print("Line no 94 : ", res)
		existing_sql = f"""
			SELECT DISTINCT i.employee
			FROM `tabHns Manual Payroll Item` i
			JOIN `tabHns Manual Payroll` p ON p.name = i.parent
			WHERE p.docstatus = 1
			AND p.date BETWEEN '{from_date}' AND '{to_date}'
		"""
		existing_emps = frappe.db.sql(existing_sql,as_dict=True)
		# print("Line no 94 : ", existing_emps)
		existing_emps = {d.employee for d in existing_emps}
	
		final = []
		if res:
			for emp in res:
				if emp.employee_code in existing_emps:
					continue
				# print("custom_hns_site_location",doc.custom_hns_site_location)
    
				site_param = read_parameter("Hns Manual Payroll", "Set Filter in Payroll")
				employee_filter = {"name": emp.employee_code, "company": doc.company}

				if site_param:
					st = site_param.replace("filter.", "").replace("frm.", "").replace("doc.", "")
					key, val = [x.strip() for x in st.split("=")]
					v = getattr(doc, val, None)
					if v: 
						employee_filter[key] = v
      
				# print("line 126",employee_filter)
				s_type = frappe.db.get_value("Employee", employee_filter, "custom_salary_type")
				emp["salary_type"] = s_type
				# print("line 126",s_type)
				emp["salary_type"] = s_type
    
				base = frappe.get_all(
        			"Salary Structure Assignment",
					filters={
						"employee": emp.employee_code,
						"company": doc.company,
						"docstatus": 1
					},
					fields=["base","salary_structure"],
					order_by="creation desc",
					limit=1
     			)
				# print("line 126",base)
				emp["basic"] = base[0].base if base else 0
				emp["salary_structure"] = base[0].salary_structure if base else 0
				final.append(emp)
			# print("Line no 110 : ", final)
			return final

	@frappe.whitelist()
	def get_overtime_hours(self, employee_code, month_no, year):
		if not frappe.db.exists("Employee", employee_code):
			frappe.throw("Employee is not found")

		month_no = int(month_no)
		year = int(year)
  
		start_date = f"{year}-{month_no:02d}-01"
		last_day = calendar.monthrange(year, month_no)[1]
		end_date = f"{year}-{month_no:02d}-{last_day}"
  
		emp_sql = f"""
			SELECT 
				SUM(b.approved_overtime_hours) AS total_approved
			FROM `tabHns OT Request` a
			INNER JOIN `tabHns Request Details` b
				ON b.parent = a.name
			WHERE b.employee_code = %s and a.docstatus = 1
			AND b.posting_date BETWEEN %s AND %s
		"""
		result = frappe.db.sql(emp_sql, (employee_code, start_date, end_date), as_dict=True)
		return result
		
      
	def on_submit(self):
		savepoint = "manual_payroll_submit"
		try:
			frappe.db.savepoint(savepoint)
			ear_ded = str(read_parameter("Hns Manual Payroll", 
					"Earning Deduction Base On Salary Structure")).lower()
			total_net_salary = 0
			total_earning = 0
			total_deduction = 0
			# fieldnames = {
			# 	"gross": "Payable Salary",
			# 	"pf": "PF",
			# 	"esic": "ESI",
			# 	"ptax": "PTax",
			# 	"tds": "TDS",
			# 	"additional_amt": "Additional 1",
			# 	"additional_amt_2": "Additional 2",
			# 	"additional_amt_3": "Additional 3",
			# 	"additional_amt_4": "Additional 4",
			# 	"additional_amt_5": "Additional 5",
			# 	"deduction_amt": "Deduction 1",
			# 	"deduction_amt_2": "Deduction 2",
			# 	"deduction_amt_3": "Deduction 3",
			# 	"deduction_amt_4": "Deduction 4",
			# 	"deduction_amt_5": "Deduction 5",
			# 	"net_salary": "net_salary",
			# 	"recovery_installment": "Recovery Installment"
			# }

			# jv_type = "Journal Entry"
			# employee_account = self.employee_gl_account
			# series = self.je_series
			# f_series = self.je_net_salary_series
			#  date =self.date
			abbr_totals = {}
			for row in self.items:
				# Hns Earning and  Deduction Entry -----------------------------------
				if ear_ded == "true":
					employee = row.employee
					company = self.company
					date = self.date
					assign_structure = frappe.get_all(
						"Salary Structure Assignment",
						filters={"employee": employee, "company": company, "custom_default": 1, "docstatus":1},
						fields=["salary_structure", "base"],
						order_by="creation desc",
						limit=1
					)
					# print("line 509",assign_structure)
					if not assign_structure:
						frappe.throw("No Salary Structure found for employee: " + employee)

					structure = assign_structure[0].salary_structure
					base_salary = assign_structure[0].base

					# sal_details = frappe.get_all(
					# 	"Salary Detail",
					# 	filters={"parent": structure},
					# 	fields=["salary_component", "abbr", "parentfield", "formula","amount_based_on_formula","amount"],
					# 	order_by="abbr",
					# )
					sal_details = frappe.db.sql(f"""SELECT 
							sd.salary_component, 
							sd.abbr, sd.parentfield, 
							sd.formula, sd.amount_based_on_formula, 
							sd.amount 
						FROM `tabSalary Detail` AS sd
						LEFT JOIN `tabSalary Component` AS sc ON sc.name = sd.salary_component
						WHERE sd.parent = '{structure}' 
						AND sc.disabled=0
						ORDER BY sd.abbr""", as_dict=1)
					# print("line 524",sal_details)
					if sal_details:
						def_precision = frappe.get_precision("Salary Detail", "amount") or frappe.get_precision("System Settings", "currency_precision")
					
						employee_details = frappe.db.get_value(
							"Employee",
							employee,
							["allow_pf", "pf_calculation", "gender","custom_allow_esi"],
							as_dict=1
						)
						# print("line 531",employee_details)
						
						calculated_amounts = {}
		
						for s_d in sal_details:
							base_date = datetime.strptime(str(date), "%Y-%m-%d")
							salary_month = base_date.month
							
							formula = (s_d.formula or "").replace("\n", " ").replace("\r", " ")
							updated_formula = formula
			
							replacements = {
								"base": flt(base_salary, def_precision),
								"payment_days": flt(row.present, def_precision),
								"total_working_days": flt(row.work_days, def_precision),
								"allow_pf": int(employee_details.get("allow_pf") or 0),
								"custom_allow_esi": int(employee_details.get("custom_allow_esi") or 0),
								"custom_allow_ptax": int(employee_details.get("custom_allow_ptax") or 0),
								"gender": f"'{employee_details.get('gender')}'",
								"pf_calculation": f"'{employee_details.get('pf_calculation')}'",
								"salary_month": salary_month,
								"getdate(start_date).month": self.month,
								"work_days" : row.work_days,
								"present": flt(row.present, def_precision),
								s_d.abbr: flt(calculated_amounts.get(s_d.abbr, 0), def_precision)
							}
						
							# print("Line no 564 : ", s_d)
							for old, new in replacements.items():
								updated_formula = updated_formula.replace(old, str(new))

							for abbr, val in calculated_amounts.items():
								updated_formula = updated_formula.replace(abbr, str(flt(val, def_precision)))

							try:
								if s_d.amount_based_on_formula:
									val = flt(eval(updated_formula), def_precision)
								else:
									val = flt(s_d.amount, def_precision)

								calculated_amounts[s_d.abbr] = val
        
								if s_d.abbr not in abbr_totals:
									abbr_totals[s_d.abbr] = 0
								abbr_totals[s_d.abbr] += val
        
							except Exception as e:
								frappe.throw(f"""
									Formula Failed for Component <b>{s_d.salary_component}</b><br><br>
									Formula: {formula}<br>
									After Replace: {updated_formula}<br><br>
									Error: {str(e)}
								""")

							print("abbr_totals:", abbr_totals)
						if not frappe.db.exists("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Earning","docstatus":1}):
							hns_earning = frappe.new_doc("Hns Earning and  Deduction")
							hns_earning.company = company
							hns_earning.date = date
							hns_earning.employee = employee
							hns_earning.type = "Earning"
							hns_earning.naming_series = "ERN-.YYYY.-.###"
							hns_earning.month = self.month
							hns_earning.work_days = row.work_days
							earning = 0
							for s_d in sal_details:
								if s_d.parentfield == "earnings":
									amount = calculated_amounts.get(s_d.abbr, 0)
									
									# total_earning += amount
									earning += amount
									
									hns_earning.append("details", {
										"component": s_d.salary_component,
										"abbr": s_d.abbr,
										"amount": round(amount)
									})
							hns_earning.save(ignore_permissions=True)
							
							hns_earning.submit()
							# row.ref_ern_id = hns_earning.name
							frappe.db.set_value(row.doctype,row.name,{"ref_ern_id": hns_earning.name})
						else :
							hns_earning = frappe.get_cached_doc("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Earning","docstatus":1})
							earning = 0
							for s_d in sal_details:
								# print("line 353",s_d.abbr)
								if s_d.parentfield == "earnings":
									amount = calculated_amounts.get(s_d.abbr, 0)
									# print("line 356",amount)
									# total_earning += amount
									earning += amount
								for row1 in hns_earning.details:
									
									if  row1.abbr == s_d.abbr :
										frappe.db.set_value(row1.doctype, row1.name, "amount", amount)
				
						if not frappe.db.exists("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Deduction","docstatus":1}):
							hns_ded = frappe.new_doc("Hns Earning and  Deduction")
							hns_ded.company = company
							hns_ded.date = date
							hns_ded.employee = employee
							hns_ded.type = "Deduction"
							hns_ded.naming_series = "DED-.YYYY.-.###"
							hns_ded.month = self.month
							hns_ded.work_days = row.work_days
							deduction = 0
							for s_d in sal_details:
								if s_d.parentfield == "deductions":
									amount = calculated_amounts.get(s_d.abbr, 0)
									# total_deduction += amount
									deduction += amount
									hns_ded.append("details", {
										"component": s_d.salary_component,
										"abbr": s_d.abbr,
										"amount": round(amount)
									})

							hns_ded.save(ignore_permissions=True)
							hns_ded.submit()
							# row.ref_ded_id = hns_ded.name
							frappe.db.set_value(row.doctype,row.name,{"ref_ded_id": hns_ded.name})
						else :
							hns_earning = frappe.get_cached_doc("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Deduction","docstatus":1})
							deduction = 0
							for s_d in sal_details:
								if s_d.parentfield == "deductions":
									amount = calculated_amounts.get(s_d.abbr, 0)
									# total_deduction += amount
									deduction += amount
								for row1 in hns_earning.details:
									if  row1.abbr == s_d.abbr :
										frappe.db.set_value(row1.doctype,row1.name,"amount",amount)
					# print("line 445",earning)
					# print("line 446",deduction)
					# row.earning = round(total_earning) or 0
					# row.deduction = round(total_deduction) or 0
					# frappe.db.set_value(row.doctype,row.name,
					# 	{
					# 		"earning": round(earning) or 0,
					# 		"deduction": round(deduction) or 0
					# 	}
					# )
					row.db_set("earning", round(earning) or 0, update_modified=False)
					row.db_set("deduction", round(deduction) or 0, update_modified=False)

					row.earning = round(earning)
					row.deduction = round(deduction)
					# print("line 404",row.earning)
					# print("line 405",row.deduction)
					# net_salary = round(flt(row.over_time_amount) + flt(row.incentive_amt) + flt(row.earning) - flt(row.deduction ) - flt(row.recovery_installment))
					fields = {
						"add": [
							"over_time_amount", "incentive_amt", "earning",
							"additional_amt", "additional_amt_2",
							"additional_amt_3", "additional_amt_4", "additional_amt_5"
						],
						"deduct": [
							"deduction", "recovery_installment",
							"deduction_amt", "deduction_amt_2", "deduction_amt_3",
							"deduction_amt_4", "deduction_amt_5"
						]
					}

					net_salary = (
						sum(flt(getattr(row, f, 0) or 0) for f in fields["add"])
						- sum(flt(getattr(row, f, 0) or 0) for f in fields["deduct"])
					)
					# print("line 640",net_salary)
					# frappe.db.set_value(row.doctype,row.name,{"net_salary": round(net_salary) or 0,})
					row.db_set("net_salary", round(net_salary), update_modified=False)
					row.net_salary = round(net_salary)
				
				total_net_salary += row.net_salary or 0
				total_earning += row.earning or 0
				total_deduction += row.deduction or 0
				
    
				# Journal Entry--------------
				
				# recovery_plan = row.recovery_plan

				# if flag == "true":
				# 	self.create_jv_from_earning_deduction(row)

				# for k, v in fieldnames.items():

				# 	if k == "net_salary":
				# 		continue    

				# 	value = row.get(k)
				# 	if not value or float(value) <= 0:
				# 		continue

				# 	if k == "recovery_installment":
				# 		account = self.get_component_account(v)
				# 		validate_account(account, k, row.employee)
				# 		self.create_journal_entry(
				# 			jv_type, employee_account, account, value,
				# 			row.employee, "dr", k, series, f_series,date, recovery_plan
				# 		)
				# 		continue

				# 	if k == "gross":
				# 		self.create_journal_entry(
				# 			jv_type, self.employee_gl_account, employee_account,
				# 			value, row.employee, "cr", k, series,date, f_series
				# 		)
				# 		continue

				# 	# if flag != "true":    
				# 	account = self.get_component_account(v)
				# 	print("Line no 256 : ", account)
				# 	validate_account(account, k, row.employee)

				# 	self.create_journal_entry(
				# 		jv_type, employee_account, account, value,
				# 		row.employee, "dr", k, series,date, f_series
				# 	)

				# if row.net_salary > 0 and self.bank_account:
				# 	self.create_journal_entry(
				# 		"Bank Entry", employee_account, self.bank_account,
				# 		row.net_salary, row.employee, "dr", k, series,date, f_series
				# 	)

				# for ref in (row.ref_ern_id, row.ref_ded_id):
				# 	if ref and frappe.db.exists("Hns Earning and  Deduction", ref):
				# 		doc = frappe.get_doc("Hns Earning and  Deduction", ref)
				# 		if doc.docstatus == 0:
				# 			doc.submit()
		
				# Hns Salary Slip Entry-------------------
	
				month = int(self.month)          
				year = self.year  
				start_date = getdate(f"{year}-{month:02d}-01")
				last_day = calendar.monthrange(year, month)[1]
				end_date = getdate(f"{year}-{month:02d}-{last_day}")
				ed = self.get_earning_deduction(row.employee, year, month)
				ed = frappe._dict(ed)
				
				existing_salary = frappe.db.exists("Hns Salary Slip",{"manual_payroll_entry": self.name , "employee" :row.employee, "docstatus" : 1})
				if not existing_salary:
				
					salary = frappe.new_doc("Hns Salary Slip")

					salary.employee = row.employee
					salary.employee_name = row.employee_name
					salary.company = self.company
					salary.posting_date = self.date
					salary.status = "Submitted"
					salary.payroll_frequency = "Monthly"
					salary.start_date = start_date
					salary.end_date = end_date
					salary.salary_structure = row.salary_structure
					salary.manual_payroll_entry = self.name
					salary.manual_payroll_item_id = row.name
					salary.working_days = row.work_days
					salary.payment_days = row.present
					salary.incentive_amount = row.incentive_amt
					salary.gross_pay = row.gross
					salary.additional_amt = row.additional_amt
					salary.additional_amt_2 = row.additional_amt_2
					salary.additional_amt_3 = row.additional_amt_3
					salary.additional_amt_4 = row.additional_amt_4
					salary.additional_amt_5 = row.additional_amt_5
					salary.deduction_amt = row.deduction_amt
					salary.deduction_amt_2 = row.deduction_amt_2
					salary.deduction_amt_3 = row.deduction_amt_3
					salary.deduction_amt_4 = row.deduction_amt_4
					salary.deduction_amt_5 = row.deduction_amt_5
					salary.recovery_installment = row.recovery_installment
					# print("line 753",row.net_salary)
					net_pay = round(row.net_salary)
					salary.net_pay = net_pay
					salary.total_in_words = in_words(net_pay)
					t_additional  = (row.additional_amt + row.additional_amt_2 + row.additional_amt_3 + row.additional_amt_4 + row.additional_amt_5)
					t_deduction  = (row.deduction_amt + row.deduction_amt_2 + row.deduction_amt_3 + row.deduction_amt_4 + row.deduction_amt_5)
					salary.total_addition = t_additional
					salary.total_deduction = t_deduction
					# Earnings
					if ear_ded == "true":
						for e in ed.earning:
							salary.append("earnings", {
								"component": e.component,
								"amount": e.amount
							})

						# Deductions
						for ded in ed.deduction:
							salary.append("deductions", {
								"component": ded.component,
								"amount": ded.amount
							})
					else :
						salary.pf = row.pf
						salary.esic = row.esic
						salary.ptax = row.ptax


					salary.save(ignore_permissions=True)
					salary.submit()
			
			# frappe.db.set_value(self.doctype,self.name,
			# 	{
			# 		"total_earning": total_earning,
			# 		"total_deduction": total_deduction,
			# 		"total_net_salary": total_net_salary
			# 	}
			# )
			self.db_set("total_earning", total_earning, update_modified=False)
			self.db_set("total_deduction", total_deduction, update_modified=False)
			self.db_set("total_net_salary", total_net_salary, update_modified=False)
			abbr_to_field = {
				"PF": "total_pf",
				"ESIC": "total_esic",
				"PT": "total_ptax",
			}

			for abbr, field in abbr_to_field.items():
				self.db_set(field, round(abbr_totals.get(abbr, 0)), update_modified=False)
    
		except Exception as e: 
			frappe.db.rollback(save_point=savepoint)
			frappe.throw(f"Error: {str(e)}")

	def cancel_and_delete(self,doctype, name):
		if frappe.db.exists(doctype, name):
			doc = frappe.get_doc(doctype, name)
			if doc.docstatus == 1:
				doc.cancel()		
			# frappe.delete_doc(
			# 	doctype,
			# 	name,
			# 	ignore_permissions=True,
			# 	force=True
			# )
   
	def on_cancel(self):
		if self.items:
			for row in self.items:
				if row.recovery_plan:
					if frappe.db.exists("Hns Recovery Plan", row.recovery_plan):
						frappe.db.set_value("Hns Recovery Plan", row.recovery_plan, {"status": "Active",
                                                        "payment_doctype": None, 
                                                        "payment_link":None, 
                                                        "ded_date":None,
                                                        "ded_amt":0})
						frappe.get_cached_doc("Hns Recovery Plan", row.recovery_plan).save()
				if row.ref_ern_id:
					self.cancel_and_delete("Hns Earning and  Deduction", row.ref_ern_id)

				if row.ref_ded_id:
					self.cancel_and_delete("Hns Earning and  Deduction", row.ref_ded_id)
				frappe.db.set_value(row.doctype,row.name,{"ref_ern_id":None,"ref_ded_id":None})
				row.ref_ern_id = None
				row.ref_ded_id = None
		
			
		if frappe.db.exists("Journal Entry",{"custom_hns_manual_payroll_id":self.name,"docstatus":1}):	
			doc_list=frappe.get_list("Journal Entry",{"custom_hns_manual_payroll_id":self.name,"docstatus":1})
			for i in doc_list:				
				frappe.get_doc("Journal Entry",i.name).cancel()
    
		if frappe.db.exists("Hns Salary Slip",{"manual_payroll_entry":self.name,"docstatus":1}):	
			doc_list=frappe.get_list("Hns Salary Slip",{"manual_payroll_entry":self.name,"docstatus":1})
			for i in doc_list:				
				frappe.get_doc("Hns Salary Slip",i.name).cancel()

	def create_journal_entry(self,type,dr_account,cr_account,amount,party,emp_mode,k,series,f_series,date,recovery=None,cheque_no=None):
		# print("line 612")
		drparty=drparty_type=crparty=crparty_type=""		
   
		doc=frappe.new_doc("Journal Entry")
		doc.voucher_type=type
		doc.naming_series = f_series if k == "net_salary" else series
		doc.company=self.company
		# doc.posting_date=self.date if k != "net_salary" else self.payment_date
		doc.posting_date = date
		if emp_mode == "cr":			
			cr_account = self.get_salary_account(party) #get_party_account("Employee", party, self.company)
			# print("Line no 275 : ", cr_account)
			crparty=party
			# print("Line no 278 : ", party)
			crparty_type="Employee"
		elif emp_mode == "dr":
			dr_account = self.get_salary_account(party) #get_party_account("Employee", party, self.company)
			# print("Line no 281 : ", dr_account)
			drparty=party
			# print("Line no 283 : ", party)
			drparty_type="Employee"
		# print("Line no 288 : ", dr_account)
		doc.append("accounts",{
			"account":dr_account,			
			"debit_in_account_currency":amount
			,"party_type":drparty_type 
			,"party":drparty
		})
		# print("Line no 295 : ", cr_account)
		doc.append("accounts",{
			"account":cr_account,			
			"credit_in_account_currency":amount
			,"party_type":crparty_type
			,"party":crparty
		})	
		if type=="Bank Entry":
			doc.cheque_no=1
			doc.cheque_date=self.date
			if cheque_no :
				doc.mode_of_payment = "Cheque"
				doc.custom_hns_cheque_no = cheque_no
		doc.total_debit=amount
		doc.total_credit=amount
		# print("line 307",k)
		if k == "recovery_installment" and type== "Journal Entry" :
			# print("line 310",k)
			emp_code = party
			emp_name = frappe.get_cached_value("Employee", {"name": party}, "employee_name")

			if emp_code == emp_name:
				doc.user_remark = emp_name
			else:
				doc.user_remark = f"{emp_code} - {emp_name}"
		doc.custom_hns_manual_payroll_id = self.name
		doc.run_method("set_missing_values") 
		# print("Line no 306 : ", doc.as_dict())
		doc.save()
		doc.submit()	
		if recovery:
			if frappe.db.exists("Hns Recovery Plan", recovery):
				rdoc = frappe.get_doc("Hns Recovery Plan", recovery)
				rdoc.status = "Recovered"
				rdoc.payment_doctype = "Journal Entry"
				rdoc.payment_link =doc.name, 
				rdoc.ded_date = self.payment_date,
				rdoc.ded_amt = amount
				rdoc.save()
	def create_summary_journal_entry(self,type,summary_rows,date,series):
		# print("line 612")
		doc = frappe.new_doc("Journal Entry")
		doc.voucher_type = type
		doc.company = self.company
		doc.posting_date = date
		doc.naming_series = series
		doc.custom_hns_manual_payroll_id = self.name
		total_debit = 0
		total_credit = 0
		for row in summary_rows:
			debit = flt(row.debit)
			credit = flt(row.credit)
			doc.append("accounts", {
				"account": row.account,
				"debit_in_account_currency": debit,
				"credit_in_account_currency": credit,
				# "debit": debit,
				# "credit": credit
			})
			total_debit += debit
			total_credit += credit
		if type=="Bank Entry":
			doc.cheque_no=1
			doc.cheque_date=date
		doc.total_debit=total_debit
		doc.total_credit=total_credit
		doc.custom_hns_manual_payroll_id = self.name
		doc.run_method("set_missing_values") 
		doc.flags.ignore_validate = True
		doc.save(ignore_permissions=True)
		doc.submit()	
		
	@frappe.whitelist()
	def submit_journal_entries(self):
		savepoint = "manual_payroll_submit"
		try:
			frappe.db.savepoint(savepoint)
			emp_wise_jv = str(read_parameter("Hns Manual Payroll", 
						"Employee wise JV Post")).lower()
			if emp_wise_jv == "true":
				self.salary_component_wise_jv()
			else :
				self.salary_component_wise_jv()
				query =  f"""
						SELECT 
							c.account,
							SUM(c.debit_in_account_currency)  AS debit,
							SUM(c.credit_in_account_currency) AS credit
						FROM `tabJournal Entry` AS h
						LEFT JOIN `tabJournal Entry Account` AS c 
							ON c.parent = h.name
						WHERE h.custom_hns_manual_payroll_id = '{self.name}'
						AND h.voucher_type = 'Journal Entry'
						GROUP BY c.account;
						"""
				print("line 751",query)
				summary_rows = frappe.db.sql(query, as_dict = True)
				print("line 752",summary_rows)
				frappe.db.rollback(save_point=savepoint)
				self.create_summary_journal_entry("Journal Entry",summary_rows,self.date,self.je_series)
					
		except Exception as e: 
			frappe.db.rollback(save_point=savepoint)
			frappe.throw(f"Error: {str(e)}")
	
	@frappe.whitelist()
	def salary_component_wise_jv(self):
		Ear_ded = str(read_parameter("Hns Manual Payroll","Earning Deduction Base On Salary Structure")).lower()
		fieldnames = {
				"gross": "Payable Salary",
				"pf": "PF",
				"esic": "ESI",
				"ptax": "PTax",
				"tds": "TDS",
				"additional_amt": "Additional 1",
				"additional_amt_2": "Additional 2",
				"additional_amt_3": "Additional 3",
				"additional_amt_4": "Additional 4",
				"additional_amt_5": "Additional 5",
				"deduction_amt": "Deduction 1",
				"deduction_amt_2": "Deduction 2",
				"deduction_amt_3": "Deduction 3",
				"deduction_amt_4": "Deduction 4",
				"deduction_amt_5": "Deduction 5",
				"net_salary": "net_salary",
				"recovery_installment": "Recovery Installment"
			}

		jv_type = "Journal Entry"
		employee_account = self.employee_gl_account
		series = self.je_series
		f_series = self.je_net_salary_series
		date = self.date
		for row in self.items:
			# print("line 708",row.employee)
			recovery_plan = row.recovery_plan

			if Ear_ded == "true":
				# print("line 711")
				self.create_jv_from_earning_deduction(row)

			for k, v in fieldnames.items():

				if k == "net_salary":
					continue    

				value = row.get(k)
				if not value or float(value) <= 0:
					continue

				if k == "recovery_installment":
					account = self.get_component_account(v)
					validate_account(account, k, row.employee)
					# print("line 726")
					self.create_journal_entry(
						jv_type, employee_account, account, value,
						row.employee, "dr", k, series, f_series,date, recovery_plan
					)
					continue

				if k == "gross":
					# print("line 731")
					self.create_journal_entry(
						jv_type, self.employee_gl_account, employee_account,
						value, row.employee, "cr", k, series, f_series,date
					)
					continue

				# if flag != "true":    
				account = self.get_component_account(v)
				# print("Line no 256 : ", account)
				validate_account(account, k, row.employee)
				# print("line 741")
				self.create_journal_entry(
					jv_type, employee_account, account, value,
					row.employee, "dr", k, series, f_series,date
				)

			# if row.net_salary > 0 and self.bank_account:
			# 	# print("line 752")
			# 	self.create_journal_entry(
			# 		"Bank Entry", employee_account, self.bank_account,
			# 		row.net_salary, row.employee, "dr", k, series,date, f_series
			# 	)

			# for ref in (row.ref_ern_id, row.ref_ded_id):
			# 	if ref and frappe.db.exists("Hns Earning and  Deduction", ref):
			# 		doc = frappe.get_doc("Hns Earning and  Deduction", ref)
			# 		if doc.docstatus == 0:
			# 			doc.submit()

	
	@frappe.whitelist()
	def submit_bank_entries(self, f_series, date):
		savepoint = "manual_payroll_bank_submit"
		try:
			frappe.db.savepoint(savepoint)

			employee_account = self.employee_gl_account
			series = self.je_series
			k = "net_salary"

			for row in self.items:
				if row.net_salary > 0 and self.bank_account:
					self.create_journal_entry("Bank Entry",employee_account,self.bank_account,row.net_salary,row.employee, "dr",k,series,f_series,date)

			emp_wise_jv = str(read_parameter("Hns Manual Payroll", 
						"Employee wise JV Post")).lower()
			if emp_wise_jv != "true":
				query = f"""
					SELECT 
						c.account,
						SUM(c.debit_in_account_currency)  AS debit,
						SUM(c.credit_in_account_currency) AS credit
					FROM `tabJournal Entry` h
					JOIN `tabJournal Entry Account` c 
						ON c.parent = h.name
					WHERE h.custom_hns_manual_payroll_id = '{self.name}'
					AND h.voucher_type = 'Bank Entry'
					GROUP BY c.account
				"""
				print("line 919",query)
				summary_rows = frappe.db.sql(query, as_dict=True)
				print("line 921",summary_rows)
				frappe.db.rollback(save_point=savepoint)
				self.create_summary_journal_entry("Bank Entry",summary_rows,date,f_series)

		except Exception as e:
			frappe.db.rollback(save_point=savepoint)
			frappe.throw(f"Error: {str(e)}")

	@frappe.whitelist()
	def has_journal_entry(self):
		return frappe.db.exists(
			"Journal Entry",
			{
				"custom_hns_manual_payroll_id": self.name,
				"docstatus": 1,
				"voucher_type" : "Journal Entry"
			}
		)
	@frappe.whitelist()
	def has_bank_entry(self):
		return frappe.db.exists(
			"Journal Entry",
			{
				"custom_hns_manual_payroll_id": self.name,
				"docstatus": 1,
				"voucher_type" : "Bank Entry"
			}
		)
	def create_jv_from_earning_deduction(self, row):
		# print("line 772")
		deductions = frappe.db.sql(f"""SELECT 
                        edi.component, 
                        edi.abbr, 
                        edi.amount 
                    FROM `tabHns Earning and  Deduction Detail` AS edi
					LEFT JOIN `tabHns Earning and  Deduction` AS ed ON ed.name = edi.parent
					WHERE ed.employee = '{row.employee}'
					AND ed.date = '{self.date}'
					AND ed.type = 'Deduction'
					AND ed.company = '{self.company}'
     				AND ed.docstatus = 1
        """, as_dict=1)
					
		# print("line 783",deductions)
		# deductions = frappe.get_all(
		# 	"Hns Earning and  Deduction Detail",
		# 	filters={
		# 		"parenttype": "Hns Earning and  Deduction",
		# 		# "parentfield": "details",
		# 		"abbr": ["in", ["PF", "PT", "ESIC"]],  
		# 		"parent": ["in", frappe.get_all(
		# 			"Hns Earning and  Deduction",
		# 			filters={
		# 				"employee": row.employee,
		# 				"date": self.date,
		# 				"type": "Deduction",
		# 				"company": self.company
		# 			},
		# 			pluck="name"
		# 		)]
		# 	},
		# 	fields=["component", "abbr", "amount"]
		# )

		for d in deductions:
			# print("line 805")
			if not d.amount or d.amount <= 0:
				continue
			
			# type_c = frappe.get_cached_value("Salary Component", d.component, "custom_manual_payroll_field")
			
			# component_name = type_c
			amount = d.amount
			# print("line 813")
			# find account mapped with salary component
			account = self.get_component_account(d.component)
			
			validate_account(account, d.component, row.employee)
			# print("line 822")
			# create JE: credit employee, debit PF/PTAX/ESIC account
			self.create_journal_entry(
				"Journal Entry",
				self.employee_gl_account,
				account,
				amount,
				row.employee,
				"dr",
				d.abbr,
				self.je_series,
				self.je_net_salary_series,
				self.date
			)

	def get_salary_account(self, party):
		if salary_account:= frappe.get_cached_value("Employee", party, "custom_salary_account"):
			return salary_account
		
		if salary_account:= self.get_component_account("Net Salary"):
			return salary_account

		return get_party_account("Employee", party, self.company)  
	
	def get_component_account(self,type):
		# print("Line no 454 : ", type)
		account = frappe.db.sql("""
			select t2.account 
			from `tabSalary Component` as t1
			left join `tabSalary Component Account` as t2 ON t2.parent = t1.name
			where t2.company = %s
			and (t1.custom_manual_payroll_field = %s or t1.name = %s)
			and t1.disabled = 0
		""", (self.company, type, type), as_dict=True) 
		# print("Line no 439 : ", account)
		if account and account[0].get("account"):
			return account[0].account
		else:
			return None

	@frappe.whitelist()
	def get_earning_deduction(self,employee, year, month):

		month = int(month)
		year = int(year)

		start_date = f"{year}-{month:02d}-01"
		last_day = calendar.monthrange(year, month)[1]
		end_date = f"{year}-{month:02d}-{last_day}"

		earning = frappe.db.sql("""
			SELECT
				c.component,
				c.amount
			FROM
				`tabHns Earning and  Deduction` AS h
			LEFT JOIN
				`tabHns Earning and  Deduction Detail` AS c
				ON h.name = c.parent
			WHERE
				h.employee = %s
				AND h.date BETWEEN %s AND %s
				AND h.type = 'Earning'
				AND h.company = %s
				AND h.docstatus = 1
		""", (employee, start_date, end_date ,self.company), as_dict=True)

		deduction = frappe.db.sql("""
			SELECT
				c.component,
				c.amount
			FROM
				`tabHns Earning and  Deduction` AS h
			LEFT JOIN
				`tabHns Earning and  Deduction Detail` AS c
				ON h.name = c.parent
			WHERE
				h.employee = %s
				AND h.date BETWEEN %s AND %s
				AND h.type = 'Deduction'
				AND h.company = %s
				AND h.docstatus = 1
		""", (employee, start_date, end_date ,self.company), as_dict=True)
		# print("line 880",earning)
		# print("line 881",deduction)
		return {
			"earning": earning,
			"deduction": deduction
		}

	# @frappe.whitelist()
	# def before_save(self):
	# 	ern_ded_p = read_parameter("Hns Manual Payroll", "Earning Deduction Base On Salary Structure")
	# 	flag = str(ern_ded_p).lower()
	# 	total_earning = 0
	# 	total_deduction = 0
	# 	if flag and flag == "true":
	# 		for emp in self.items:
	# 			employee = emp.employee
	# 			company = self.company
	# 			date = self.date

	# 			assign_structure = frappe.get_all(
	# 				"Salary Structure Assignment",
	# 				filters={"employee": employee, "company": company, "custom_default": 1, "docstatus":1},
	# 				fields=["salary_structure", "base"],
	# 				order_by="creation desc",
	# 				limit=1
	# 			)
	# 			# print("line 509",assign_structure)
	# 			if not assign_structure:
	# 				frappe.throw("No Salary Structure found for employee: " + employee)

	# 			structure = assign_structure[0].salary_structure
	# 			base_salary = assign_structure[0].base

	# 			# sal_details = frappe.get_all(
	# 			# 	"Salary Detail",
	# 			# 	filters={"parent": structure},
	# 			# 	fields=["salary_component", "abbr", "parentfield", "formula","amount_based_on_formula","amount"],
	# 			# 	order_by="abbr",
	# 			# )
	# 			sal_details = frappe.db.sql(f"""SELECT 
	# 					sd.salary_component, 
	# 					sd.abbr, sd.parentfield, 
	# 					sd.formula, sd.amount_based_on_formula, 
	# 					sd.amount 
	# 				FROM `tabSalary Detail` AS sd
	# 				LEFT JOIN `tabSalary Component` AS sc ON sc.name = sd.salary_component
	# 				WHERE sd.parent = '{structure}' 
	# 				AND sc.disabled=0
	# 				ORDER BY sd.abbr""", as_dict=1)
	# 			# print("line 524",sal_details)
	# 			if sal_details:
	# 				def_precision = frappe.get_precision("Salary Detail", "amount") or frappe.get_precision("System Settings", "currency_precision")
				
	# 				employee_details = frappe.db.get_value(
	# 					"Employee",
	# 					employee,
	# 					["allow_pf", "pf_calculation", "gender","custom_allow_esi"],
	# 					as_dict=1
	# 				)
	# 				# print("line 531",employee_details)
					
	# 				calculated_amounts = {}
     
	# 				for row in sal_details:
	# 					base_date = datetime.strptime(str(date), "%Y-%m-%d")
	# 					salary_month = base_date.month
						
	# 					formula = (row.formula or "").replace("\n", " ").replace("\r", " ")
	# 					updated_formula = formula
         
	# 					replacements = {
	# 						"base": flt(base_salary, def_precision),
	# 						"payment_days": flt(emp.present, def_precision),
	# 						"total_working_days": flt(emp.work_days, def_precision),
	# 						"allow_pf": int(employee_details.get("allow_pf") or 0),
	# 						"custom_allow_esi": int(employee_details.get("custom_allow_esi") or 0),
	# 						"custom_allow_ptax": int(employee_details.get("custom_allow_ptax") or 0),
	# 						"gender": f"'{employee_details.get('gender')}'",
	# 						"pf_calculation": f"'{employee_details.get('pf_calculation')}'",
	# 						"salary_month": salary_month,
	# 						"getdate(start_date).month": self.month,
	# 						"work_days" : emp.work_days,
	# 						"present": flt(emp.present, def_precision),
	# 						row.abbr: flt(calculated_amounts.get(row.abbr, 0), def_precision)
	# 					}
					
	# 					# print("Line no 564 : ", row)
	# 					for old, new in replacements.items():
	# 						updated_formula = updated_formula.replace(old, str(new))

	# 					for abbr, val in calculated_amounts.items():
	# 						updated_formula = updated_formula.replace(abbr, str(flt(val, def_precision)))

	# 					try:
	# 						if row.amount_based_on_formula:
	# 							val = flt(eval(updated_formula), def_precision)
	# 						else:
	# 							val = flt(row.amount, def_precision)

	# 						calculated_amounts[row.abbr] = val

	# 					except Exception as e:
	# 						frappe.throw(f"""
	# 							Formula Failed for Component <b>{row.salary_component}</b><br><br>
	# 							Formula: {formula}<br>
	# 							After Replace: {updated_formula}<br><br>
	# 							Error: {str(e)}
	# 						""")

	# 					# print("Calculated:", calculated_amounts)
	# 				if not frappe.db.exists("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Earning"}):
	# 					hns_earning = frappe.new_doc("Hns Earning and  Deduction")
	# 					hns_earning.company = company
	# 					hns_earning.date = date
	# 					hns_earning.employee = employee
	# 					hns_earning.type = "Earning"
	# 					hns_earning.naming_series = "ERN-.YYYY.-.###"
	# 					hns_earning.month = self.month
	# 					hns_earning.work_days = emp.work_days
	# 					for row in sal_details:
	# 						if row.parentfield == "earnings":
	# 							amount = calculated_amounts.get(row.abbr, 0)
								
	# 							total_earning += amount
								
	# 							hns_earning.append("details", {
	# 								"component": row.salary_component,
	# 								"abbr": row.abbr,
	# 								"amount": round(amount)
	# 							})
	# 					hns_earning.save(ignore_permissions=True)
						
	# 					hns_earning.submit()
	# 					emp.ref_ern_id = hns_earning.name
	# 				else :
	# 					hns_earning = frappe.get_cached_doc("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Earning"})
	# 					for row in sal_details:
							
	# 						if row.parentfield == "earnings":
	# 							amount = calculated_amounts.get(row.abbr, 0)
	# 							total_earning += amount
	# 						for row1 in hns_earning.details:
								
	# 							if  row1.abbr == row.abbr :
	# 								frappe.db.set_value(row1.doctype, row1.name, "amount", amount)
			
	# 				if not frappe.db.exists("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Deduction"}):
	# 					hns_ded = frappe.new_doc("Hns Earning and  Deduction")
	# 					hns_ded.company = company
	# 					hns_ded.date = date
	# 					hns_ded.employee = employee
	# 					hns_ded.type = "Deduction"
	# 					hns_ded.naming_series = "DED-.YYYY.-.###"
	# 					hns_ded.month = self.month
	# 					hns_ded.work_days = emp.work_days
	# 					for row in sal_details:
	# 						if row.parentfield == "deductions":
	# 							amount = calculated_amounts.get(row.abbr, 0)
	# 							total_deduction += amount
	# 							hns_ded.append("details", {
	# 								"component": row.salary_component,
	# 								"abbr": row.abbr,
	# 								"amount": round(amount)
	# 							})

	# 					hns_ded.save(ignore_permissions=True)
	# 					hns_ded.submit()
	# 					emp.ref_ded_id = hns_ded.name
	# 				else :
	# 					hns_earning = frappe.get_cached_doc("Hns Earning and  Deduction", {"company": company,"employee": employee,"month": self.month,"type": "Deduction"})
	# 					for row in sal_details:
	# 						if row.parentfield == "deductions":
	# 							amount = calculated_amounts.get(row.abbr, 0)
	# 							total_deduction += amount
	# 						for row1 in hns_earning.details:
	# 							if  row1.abbr == row.abbr :
	# 								frappe.db.set_value(row1.doctype,row1.name,"amount",amount)
				
	# 			emp.earning = round(total_earning) or 0
	# 			emp.deduction = round(total_deduction) or 0
				
	# 			# net_salary = round(flt(emp.over_time_amount) + flt(emp.incentive_amt) + flt(emp.earning) - flt(emp.deduction ) - flt(emp.recovery_installment))
	# 			fields = {
	# 				"add": [
	# 					"over_time_amount", "incentive_amt", "earning",
	# 					"additional_amt", "additional_amt_2",
	# 					"additional_amt_3", "additional_amt_4", "additional_amt_5"
	# 				],
	# 				"deduct": [
	# 					"deduction", "recovery_installment",
	# 					"deduction_amt", "deduction_amt_2", "deduction_amt_3",
	# 					"deduction_amt_4", "deduction_amt_5"
	# 				]
	# 			}

	# 			net_salary = (
	# 				sum(flt(getattr(emp, f, 0) or 0) for f in fields["add"])
	# 				- sum(flt(getattr(emp, f, 0) or 0) for f in fields["deduct"])
	# 			)
	# 			# print("line 640",net_salary)
	# 			emp.net_salary = round(net_salary)
	# 		self.total_net_salary = 0
	# 		self.total_earning = 0
	# 		self.total_deduction = 0

	# 		for row in self.items or []:
	# 			self.total_net_salary += row.net_salary or 0
	# 			self.total_earning += row.earning or 0
	# 			self.total_deduction += row.deduction or 0

				
				
	# # def get_existing_doc(self, company, employee, month, doc_type):
	# # 	return frappe.get_all(
	# # 		"Hns Earning and  Deduction",
	# # 		filters={
	# # 			"company": company,
	# # 			"employee": employee,
	# # 			"month": month,
	# # 			"type": doc_type
	# # 		},
	# # 		fields=["name"],
	# # 		limit=1
	# # 	)

			
def validate_account(account, column_name, employee):
    # print("line 246",account)
    # print("line 247",column_name)
    # print("line 248",employee)
    if not account:
        doctype_name = "Salary Component"
        list_link = f'<a href="/app/list/{doctype_name}" target="_blank">{doctype_name}</a>'
        frappe.throw(
            f"Account must be defined in <b>{list_link}</b> for column <b>{column_name} - {employee}</b> . "
        )

