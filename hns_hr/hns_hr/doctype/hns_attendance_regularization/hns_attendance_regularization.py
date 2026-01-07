# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from erpnext.accounts.utils import get_datetime

class HnsAttendanceRegularization(Document):
	def validate(self):
		if self.mode == 'Both':
			if get_datetime(self.out_time) < get_datetime(self.in_time):
				frappe.throw(("Out Time cannot be before In Time."))

	def before_save(self):						
		if self.approve_status == 'Approve':
			if self.mode == 'In':
				gen_atte(self.employee,"IN",self.in_time)
			elif self.mode == 'Out':
				gen_atte(self.employee,"OUT",self.out_time)
			elif self.mode == 'Both':
				gen_atte(self.employee,"IN",self.in_time)
				gen_atte(self.employee,"OUT",self.out_time)
			

def gen_atte(employee,mode,mdatetime):	
	mtime = get_datetime(mdatetime).strftime("%Y-%m-%d %H:%M")
	mtime1 = get_datetime(mdatetime).strftime("%d-%m-%Y %H:%M")

	sql = f"select * from `tabEmployee Checkin` where employee='{employee}' and date_format(time,'%Y-%m-%d %H:%i') ='{mtime}'"	
	aa = frappe.db.sql(sql,as_dict=True)
	if not aa:
		employee_details = frappe.db.get_value("Employee", employee, ["employee_name", "default_shift"], as_dict=1)
		doc = frappe.new_doc("Employee Checkin")
		doc.employee = employee
		doc.log_type = mode
		doc.shift = employee_details.default_shift if employee_details.default_shift else ''
		doc.time = mdatetime
		# doc.fetch_shift()
		# doc.flags.ignore_validate = True
		doc.save()
	else:
		frappe.throw(f"Entry Already exists In this time format {mtime1}")