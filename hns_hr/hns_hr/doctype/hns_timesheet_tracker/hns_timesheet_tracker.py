# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsTimesheetTracker(Document):
	pass
	@frappe.whitelist()
	def get_data(self,method):
		pname = frappe.db.get_value("Project",self.project_code,"project_name")

		return pname
	
	@frappe.whitelist()
	def get_data1(self,method):
		ename = frappe.db.get_value("Employee",self.employee_code,"employee")

		return ename

	# @frappe.whitelist()
	# def fetch_data(self,method):
	# 	print("Line 11")
	# 	pname = frappe.db.get_value("Project",self.project,"project_name")

	# 	return pname
	
	@frappe.whitelist()
	def get_temployee(self,method):
		employee = frappe.db.get_value("Employee",{"custom_tracker_employee":self.workers},"name")

		return employee

	@frappe.whitelist()
	def get_tproject(self,method):
		project = frappe.db.get_value("Project",{"custom_tracker_project":self.project},"project_name")

		return project