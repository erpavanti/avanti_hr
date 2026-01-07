# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsRecoveryPlan(Document):
	def on_update(self):
		sql = f"""
				select sum(ded_amt) AS amount
				from `tabHns Recovery Plan`
				where payment_link != '' and reference_doctype = '{self.reference_doctype}'
			"""
		total_recovery_data = frappe.db.sql(sql,as_dict=1)
  
		total_recovery = total_recovery_data[0].get("amount") or 0
		if total_recovery > 0:
			loan_amt = frappe.db.get_value("Hns Loan Master",{"name":self.reference_doctype},["full_loan_amount"])
			if loan_amt:
				bal = loan_amt - total_recovery
				frappe.db.set_value("Hns Loan Master",{"name":self.reference_doctype},"loan_balance",bal)

	def on_trash(self):
		if frappe.db.exists("Hns Loan Master", {"name": self.reference_doctype, "docstatus": 1}):
			frappe.throw("Cannot Delete This Document")
   
		print("line 25")
		sql = f"""
				select sum(ded_amt) AS amount
				from `tabHns Recovery Plan`
				where payment_link != '' and reference_doctype = '{self.reference_doctype}' 
    			and name != '{self.name}'
			"""
		total_recovery_data = frappe.db.sql(sql,as_dict=1)
  
		total_recovery = total_recovery_data[0].get("amount") or 0
		loan_amt = frappe.db.get_value("Hns Loan Master",{"name":self.reference_doctype},["full_loan_amount"])
		if total_recovery > 0:
			if loan_amt:
				bal = loan_amt - total_recovery
				frappe.db.set_value("Hns Loan Master",{"name":self.reference_doctype},"loan_balance",bal)
		else:
			frappe.db.set_value("Hns Loan Master",{"name":self.reference_doctype},"loan_balance",0)