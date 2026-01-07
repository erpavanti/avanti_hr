# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json
import frappe
from frappe.model.document import Document


class HnsDisbursementPlan(Document):
    # start -- komal -- 29-10-2025 -- Add validation for actual_date
	def validate(doc):
		if doc.plan_date and doc.actual_date:
			if doc.plan_date > doc.actual_date:
				frappe.throw("Actual Date must be after Plan Date")
		# end -- komal -- 29-10-2025 -- Add validation for actual_date
  
		# start -- jagruti -- 12-11-2025 -- Add validation for duplication
		if frappe.db.exists(
			"Hns Disbursement Plan",
			{
				"employee": doc.employee,
				"plan_date": doc.plan_date,
				"reference_doctype": doc.reference_doctype,
				"name": ["!=", doc.name]
			}
		):
			frappe.throw("A Disbursement Plan already exists for same values")
		# end -- jagruti -- 12-11-2025 -- Add validation for duplication
    
    # start -- jagruti -- 13-12-2025 -- Create JV from Disbursement
	@frappe.whitelist()
	def create_journal_entry(doc):
		# print("line 32")
		if isinstance(doc, str):
			doc = json.loads(doc)

		source_doc = frappe.get_doc(doc.get('doctype'), doc.get('name'))
		new_doc = frappe.new_doc("Journal Entry")
		new_doc.voucher_type = "Journal Entry"
		new_doc.date = source_doc.plan_date
		new_doc.custom_hns_disbursement_plan_list = source_doc.name
  
		emp_name = frappe.get_cached_value("Employee", {"name":source_doc.employee}, "employee_name")
		
		if source_doc.employee == emp_name:
			new_doc.user_remark = emp_name
		else:
			new_doc.user_remark = f"{source_doc.employee} - {emp_name}"
   
		loan_account, bank_account = frappe.get_cached_value("Hns Loan Master", source_doc.reference_doctype,  ["loan_account", "bank_account"])
  
  
		new_doc.append("accounts", {
			"account": loan_account,
			"party_type": "Employee",
			"debit_in_account_currency": source_doc.amount_disbursed,
		})
		new_doc.append("accounts", {
			"account": bank_account,
			"credit_in_account_currency": source_doc.amount_disbursed
		})
  
		return new_doc.as_dict()
	# end -- jagruti -- 13-12-2025 -- Create JV from Disbursement