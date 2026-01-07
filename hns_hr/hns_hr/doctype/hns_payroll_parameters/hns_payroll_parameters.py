# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsPayrollParameters(Document):
	def validate(doc):
		if not doc.penalty_details:
			frappe.throw("Penalty Details Table Cannot be Blank")
		else:
			for p in doc.penalty_details:
				duplicate_flag = any(p.idx != row.idx and p.penalty_base == row.penalty_base for row in doc.penalty_details)
				if duplicate_flag:
					frappe.throw(f"<b>Row {p.idx} :</b> Penalty Base <b>{p.penalty_base}</b> Appears Multiple Times in Table")
				elif p.grace_days < 1:
					frappe.throw(f"<b>Row {p.idx} :</b> Grace Days cannot be less than 1")

		if not doc.details:
			frappe.throw("Parameter Timing Table Cannot be Blank")
		else:
			for i in doc.details:
				duplicate_flag = any(i.idx != row.idx and i.attendance_status == row.attendance_status for row in doc.details)
				if duplicate_flag:
					frappe.throw(f"<b>Row {i.idx} :</b> Attendance Status <b>{i.attendance_status}</b> Appears Multiple Times in Table")