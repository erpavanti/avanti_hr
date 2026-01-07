# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import time_diff_in_hours, to_timedelta, get_datetime, time_diff_in_seconds, add_days, add_to_date
from frappe.model.document import Document
from frappe.utils.data import get_time, getdate
from datetime import datetime, date, timedelta

class HnsEmployeeCheckinSummary(Document):
	def absent_field_changes(doc, log_type="Absent", present_hours=0):
		absent_datetime = f"{doc.date} {to_timedelta('00:00:00')}"
		doc.log_type = log_type
		doc.first_in_datetime = get_datetime(str(absent_datetime))
		doc.first_in = to_timedelta('00:00:00')
		doc.last_out_datetime = get_datetime(str(absent_datetime))
		doc.last_out = to_timedelta('00:00:00')
		doc.late_in = 0
		doc.early_out = 0
		doc.short_min = 0
		doc.present_hours = present_hours
		doc.actual_overtime_hours = 0
		doc.overtime_hours = 0
		doc.approved_overtime_hours = 0
		doc.is_absent = 1

	def validate(self):
		if self.employee_code and self.date:
			pay_cat = frappe.get_cached_value("Employee",self.employee_code,"custom_payroll_category")
			holiday_dedu = frappe.get_cached_value("Hns Payroll Parameters",pay_cat,"holiday_by_dedu")
			late_policy = dict(frappe.db.get_all("Hns Payroll Penalty Detail", filters={"parent":pay_cat}, fields=["penalty_base", "apply_deduction"],as_list=1))
			default_holiday_list = None
			default_shift = None
			log_type = "Absent"
			shift_start_time = to_timedelta('00:00:00')
			shift_end_time = to_timedelta('00:00:00')
			shift_hours = 0
			total_hours = 0
			employee_details = frappe.db.get_value("Employee",{
				"name": self.employee_code
			}, [
				"default_shift", "holiday_list",
				"date_of_joining", "relieving_date","custom_include_holidays_in_total_no_of_working_days"
			], as_dict=1)   
			if not default_holiday_list:

				if employee_details.date_of_joining and getdate(employee_details.date_of_joining) > getdate(self.date):
					frappe.throw(
						f"Cannot Generate Employee Checkin Summary For Date : <b>{self.date}</b><br>\
							Since Employee : <b>{self.employee_name}</b> Joined on <b>{employee_details.date_of_joining}</b>"
					)
				if employee_details.relieving_date and getdate(self.date) >= getdate(employee_details.relieving_date):
					frappe.throw(
						f"Cannot Generate Employee Checkin Summary For Date : <b>{self.date}</b><br>\
							Since Employee : <b>{self.employee_name}</b> Left on <b>{employee_details.date_of_joining}</b>"
					)
				# print("Line 56 ",self.date)
				if self.shift:
					default_shift = self.shift
				elif employee_details.default_shift:
					default_shift = employee_details.default_shift

				if not default_shift and self.based_on_hns_standard==1:
					frappe.throw(
						f"Shift Missing for Employee : <b>{self.employee_name}</b>"
					)
				elif default_shift:
					shift_details = frappe.db.get_value("Shift Type",{
						"name": default_shift
					},[
						"holiday_list", "start_time", "end_time"
					],as_dict=1)

					if shift_details.holiday_list:
						default_holiday_list = shift_details.holiday_list
					elif employee_details.holiday_list:
						default_holiday_list = employee_details.holiday_list
					elif self.based_on_hns_standard==1:
						frappe.throw(
							f"Default Holiday List Missing in Shift Type: <b>{default_shift}</b>\
								and Employee : <b>{self.employee_name}</b>"
						)
					# print("Line 82 ",default_holiday_list)
					shift_start_time = shift_details.get('start_time')
					shift_end_time = shift_details.get('end_time')
					
					shift_start_seconds = shift_details.get('start_time').total_seconds()
					shift_start_hours = shift_start_seconds/3600

					shift_end_seconds = shift_details.get('end_time').total_seconds()
					shift_end_hours = shift_end_seconds/3600

					if shift_start_time > shift_end_time:
						shift_hours = (shift_start_hours - shift_end_hours)
					else:
						shift_hours = (shift_end_hours - shift_start_hours)

					holiday_filter = {
						"parent" : default_holiday_list,
						"holiday_date" : self.date
					}
					# print("Line 101 ",shift_hours)
					if frappe.db.exists("Holiday",holiday_filter):
						absent_date_details = frappe.db.get_value("Holiday",holiday_filter, ["weekly_off","description"], as_dict=1)
						self.is_holiday = 1
						# print("Line 104 ",absent_date_details.get('weekly_off'))
						# print("Line 105 ",employee_details.custom_include_holidays_in_total_no_of_working_days)
						if absent_date_details.get('weekly_off'):
							log_type = "Absent-Weekly Off"
							total_hours = abs(shift_hours)		
						else:
							log_type = "Absent-Holiday"
							total_hours = abs(shift_hours)
					else:
						log_type = "Absent"
			self.shift = default_shift
			self.present_hours = total_hours
			self.log_type = log_type if not self.log_type else self.log_type
			if self.log_type == "Absent-Weekly Off":
				if employee_details.custom_include_holidays_in_total_no_of_working_days == False:
					self.present_hours = 0
				
				
			# if frappe.db.exists("Employee Checkin", {
			# 	'employee': doc.employee_code,
			# 	'custom_punch_date': doc.date,
			# 	'custom_hns_log_type': "First In"
			# }) and doc.based_on_hns_standard:
			# 	first_in_details = frappe.db.get_value("Employee Checkin", {
			# 		'employee': doc.employee_code,
			# 		'custom_punch_date': doc.date,
			# 		'custom_hns_log_type': "First In"
			# 	}, [
			# 		"time", "shift",
			# 		"custom_late_in_mins", "custom_punch_time",
			# 		"shift_start","shift_end"
			# 	], as_dict=1)
			# 	shift_time_in_hours = time_diff_in_hours(first_in_details.shift_end, first_in_details.shift_start)
			# 	shift_time_in_min = round(float(time_diff_in_seconds(first_in_details.shift_end, first_in_details.shift_start))/60)

			# 	doc.first_in = first_in_details.custom_punch_time
			# 	doc.first_in_datetime = first_in_details.time
			# 	doc.late_in = first_in_details.custom_late_in_mins
			# 	doc.shift = first_in_details.shift
			# 	doc.log_type = "NA"
			# 	doc.is_absent = 0

			# 	if shift_start_time > shift_end_time:
			# 		doc.date = add_days(doc.date, 1)

			# 	if frappe.db.exists("Employee Checkin",{
			# 		'employee': doc.employee_code,
			# 		'custom_punch_date': doc.date,
			# 		'custom_hns_log_type': "Last Out"
			# 	}):
			# 		last_out_details = frappe.db.get_value("Employee Checkin", {
			# 			'employee': doc.employee_code,
			# 			'custom_punch_date': doc.date,
			# 			'custom_hns_log_type': "Last Out"
			# 		}, [
			# 			"time","custom_delta_mins", "custom_punch_time",
			# 			"custom_late_in_mins","custom_early_out_mins",
			# 			"custom_present_mins","custom_present_hours"
			# 		], as_dict=1)

			# 		doc.last_out = last_out_details.custom_punch_time
			# 		doc.last_out_datetime = last_out_details.time
			# 		doc.early_out = last_out_details.custom_early_out_mins
			# 		doc.short_min = shift_time_in_min - last_out_details.custom_present_mins
			# 		doc.log_type = "Present"

			# 		if last_out_details.custom_present_hours > shift_time_in_hours:
			# 			doc.present_hours = shift_time_in_hours
			# 			doc.actual_overtime_hours = last_out_details.custom_present_hours - shift_time_in_hours
			# 		else:
			# 			doc.present_hours = last_out_details.custom_present_hours
			# 			doc.actual_overtime_hours =  0

			if 'Absent' in self.log_type:
				self.absent_field_changes(self.log_type, self.present_hours)
			elif self.log_type == 'Present':
				emp_first_in = get_time(self.first_in_datetime)
				emp_late_out = get_time(self.last_out_datetime)
				self.first_in = emp_first_in
				self.last_out = emp_late_out
				if not self.based_on_hns_standard:
					shift_start_time_obj = final_start_time = (datetime.min + shift_start_time).time()
					shift_end_time_obj = final_end_time = (datetime.min + shift_end_time).time()
					pdoc = frappe.get_all("Hns Payroll Penalty Detail", {"parent":pay_cat}, ["penalty_base", "threshold_minutes"])
					# print("Line no 190 : ", pdoc)
					if pdoc:
						for n in pdoc:
							if n.penalty_base == "Late In":
								dt = datetime.combine(datetime.today(), shift_start_time_obj) + timedelta(minutes=n.threshold_minutes)
								final_start_time = dt.time()
								# final_start_time = get_time(add_to_date(shift_start_time, minutes=int(n.threshold_minutes)))
							
							if n.penalty_base == "Early Out":
								dt = datetime.combine(datetime.today(), shift_end_time_obj) - timedelta(minutes=n.threshold_minutes)
								final_end_time = dt.time()
								# final_end_time = get_time(add_to_date(shift_end_time, minutes=int(-n.threshold_minutes)))
							# else:
							# 	final_start_time = shift_start_time_obj
							# 	final_end_time = shift_end_time_obj
					else:
						final_start_time = shift_start_time_obj
						final_end_time = shift_end_time_obj

					# print("Line No 209 : ", final_start_time)
					# print("Line No 210 : ", emp_first_in)
					# print("Line No 211 : ", final_end_time)
					# print("Line No 212 : ", emp_late_out)
					if emp_first_in <= final_start_time and emp_late_out >= final_end_time:
						self.present_hours = abs(shift_hours)
					else:
						self.present_hours = time_diff_in_hours(str(self.last_out_datetime), str(self.first_in_datetime))
					
					# print("Line No 218 : ", self.present_hours)
					if self.present_hours > abs(shift_hours):
						self.actual_overtime_hours = (self.present_hours - shift_hours)
						self.present_hours = abs(shift_hours)
				ot_req_filter = {
					'employee_code': self.employee_code,
					'posting_date': self.date,
					'docstatus': 1
				}
				if frappe.db.exists("Hns Request Details", ot_req_filter):
					ot_req = frappe.db.get_value("Hns Request Details", ot_req_filter, [
						'overtime_hours',
						'approved_overtime_hours'
					], as_dict=1)
					self.overtime_hours = ot_req.overtime_hours
					self.approved_overtime_hours = ot_req.approved_overtime_hours
				if abs(self.present_hours) <= 0.001:
					# frappe.throw("Present Hours connot be less than 0.001")
					pass
				else:
					self.is_absent = 0
					if self.is_holiday == 1:
						self.actual_overtime_hours = self.present_hours
						if self.log_type == "Present":
							if employee_details.custom_include_holidays_in_total_no_of_working_days == False:
								pass
							else:
								self.present_hours = abs(shift_hours)

			if self.is_holiday == 1 and holiday_dedu:
				self.late_in = 0
				self.early_out = 0
				self.short_min = 0