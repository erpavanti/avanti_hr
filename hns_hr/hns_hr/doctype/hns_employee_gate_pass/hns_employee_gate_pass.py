# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, time_diff, get_datetime, getdate, get_first_day, get_last_day

class HnsEmployeeGatePass(Document):
	def before_save(doc):
		if doc.is_new():
			doc.out_datetime = now_datetime()
		if doc.status != "Pending":
			doc.db_set("status", 'Pending')
		if doc.permission_time <= 0:
			frappe.throw(f"Add Permission Time for Further Process")

	@frappe.whitelist()
	def get_balance_hours(doc):
		balance_time = 2
		entry_date = getdate(doc.out_datetime)
		month_start = get_first_day(entry_date)
		month_end = get_last_day(entry_date)

		month_start_datetime = get_datetime(f"{month_start} 00:00:00")
		month_end_datetime = get_datetime(f"{month_end} 23:59:59")

		previous_data = frappe.get_all("Hns Employee Gate Pass",filters={
			'employee' : doc.employee,
			'docstatus' : 1,
			'out_datetime' : ['between', month_start_datetime, month_end_datetime]
		},fields=['name', "actual_out_time"])

		previous_out_time = 0
		if previous_data:
			for record in previous_data:
				previous_out_time = float(record.get('actual_out_time'))
				balance_time -= previous_out_time
		
		if balance_time < 0:
			balance_time = 0

		return balance_time

	@frappe.whitelist()
	def check_out(doc):
		doc.db_set("out_datetime", now_datetime())
		return True

	@frappe.whitelist()
	def check_in(doc):
		difference_time = 0
		doc.db_set("status", "Close")
		doc.db_set("in_datetime", now_datetime())
		time_difference = time_diff(str(doc.in_datetime), str(doc.out_datetime))
		total_seconds = time_difference.total_seconds()
		total_hours = total_seconds / 3600
		ac_time = round(total_hours*1, 2)
		doc.db_set("actual_out_time", ac_time)

		if doc.permission_time <  ac_time:
			difference_time = ac_time - doc.permission_time
			doc.db_set("difference_hours", difference_time)
			doc.db_set("deducted_time_hours", difference_time)
		else:
			doc.db_set("difference_hours", 0)
			doc.db_set("deducted_time_hours", 0)
		return True