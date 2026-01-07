import frappe
from frappe.utils import getdate
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from erpnext.setup.doctype.employee.employee import get_holiday_list_for_employee

from hrms.payroll.doctype.salary_slip.salary_slip import (
    SalarySlip as _SalarySlip
)

HOLIDAYS_BETWEEN_DATES = "holidays_between_dates"
LEAVE_TYPE_MAP = "leave_type_map"

class SalarySlip(_SalarySlip):
	def get_employee_attendance(self, start_date, end_date):
		attendance = frappe.qb.DocType("Attendance")

		attendance_details = (
			frappe.qb.from_(attendance)
			.select(attendance.attendance_date, attendance.status, attendance.leave_type)
			.where(
				(attendance.status.isin([
					"Absent", "Half Day", "On Leave", "Quarter Day", "Three Fourth Day"
				])) # Extra Attendance Status added by Nakib for Quarter Day & Three Fourth Day (20-01-2025)
				& (attendance.employee == self.employee)
				& (attendance.docstatus == 1)
				& (attendance.attendance_date.between(start_date, end_date))
			)
		).run(as_dict=1)

		return attendance_details	

	# def calculate_lwp_ppl_and_absent_days_based_on_attendance(
	# 	self, holidays, daily_wages_fraction_for_half_day, consider_marked_attendance_on_holidays
	# ):
	# 	lwp = 0
	# 	absent = 0

	# 	mleave_types = frappe.get_all(
	# 		"Leave Type",
	# 		fields=["name", "is_lwp", "is_ppl", "fraction_of_daily_salary_per_leave", "include_holiday"],
	# 	)
	# 	leave_type_map = {leave_type.name: leave_type for leave_type in mleave_types}
	# 	# leave_type_map = self.get_leave_type_map() ## Please Dont Use This Function

		
	# 	attendance_details = self.get_employee_attendance(
	# 		start_date=self.start_date, end_date=self.actual_end_date
	# 	)

	# 	for d in attendance_details:
	# 		if (
	# 			d.status in ("Half Day", "On Leave")
	# 			and d.leave_type
	# 			and d.leave_type not in leave_type_map.keys()
	# 		):
	# 			continue

	# 		# skip counting absent on holidays
	# 		if not consider_marked_attendance_on_holidays and getdate(d.attendance_date) in holidays:
	# 			if d.status in ["Absent", "Half Day"] or (
	# 				d.leave_type
	# 				and d.leave_type in leave_type_map.keys()
	# 				and not leave_type_map[d.leave_type]["include_holiday"]
	# 			):
	# 				continue

	# 		if d.leave_type and leave_type_map.get(d.leave_type):
	# 			fraction_of_daily_salary_per_leave = leave_type_map[d.leave_type][
	# 				"fraction_of_daily_salary_per_leave"
	# 			]

	# 		if d.status == "Half Day" and d.leave_type and d.leave_type in leave_type_map.keys():
	# 			equivalent_lwp = 1 - daily_wages_fraction_for_half_day

	# 			if leave_type_map[d.leave_type]["is_ppl"]:
	# 				equivalent_lwp *= (
	# 					fraction_of_daily_salary_per_leave if fraction_of_daily_salary_per_leave else 1
	# 				)
	# 			lwp += equivalent_lwp

	# 		elif d.status == "On Leave" and d.leave_type and d.leave_type in leave_type_map.keys():
	# 			equivalent_lwp = 1
	# 			if leave_type_map[d.leave_type]["is_ppl"]:
	# 				equivalent_lwp *= (
	# 					fraction_of_daily_salary_per_leave if fraction_of_daily_salary_per_leave else 1
	# 				)
	# 			lwp += equivalent_lwp

	# 		# ---> Start Overrides this code for Quarter Day and Three Fourth Day calculation - Nakib (20-01-2025)
	# 		# Check if Atteendance is in "Quarter Day" then remove Fraction of Daily Salary per Leave from Relevant Leave Type			
	# 		elif d.status == "Quarter Day" and d.leave_type and d.leave_type in leave_type_map.keys():
	# 			# lwp += 0.75
	# 			lwp += (leave_type_map[d.leave_type]['fraction_of_daily_salary_per_leave'])

	# 		# Check if Atteendance is in "Three Fourth Day" then remove Fraction of Daily Salary per Leave from Relevant Leave Type:
	# 		elif d.status == "Three Fourth Day" and d.leave_type and d.leave_type in leave_type_map.keys():
	# 			# lwp += 0.25
	# 			lwp += (leave_type_map[d.leave_type]['fraction_of_daily_salary_per_leave'])
	# 		# Override code Ends <---

	# 		elif d.status == "Absent":
	# 			absent += 1

	# 	return lwp, absent

	
	
	def get_holidays_for_employee(self, start_date, end_date):
		holiday_list = get_holiday_list_for_employee(self.employee)
		key = f"{holiday_list}:{start_date}:{end_date}"
		# holiday_dates = frappe.cache().hget(HOLIDAYS_BETWEEN_DATES, key)
		holiday_dates = None
		
		if not holiday_dates:
			holiday_dates = get_holiday_dates_between(holiday_list, start_date, end_date)
			frappe.cache().hset(HOLIDAYS_BETWEEN_DATES, key, holiday_dates)
			
		return holiday_dates	

def get_holiday_dates_between(
	holiday_list: str,
	start_date: str,
	end_date: str,
	skip_weekly_offs: bool = False,
) -> list:
	Holiday = frappe.qb.DocType("Holiday")
	if read_parameter("Salary Slip", 'Only_Exclude_WeeklyOff_in_SalarySlip') == "True":
		query = (
			frappe.qb.from_(Holiday)
			.select(Holiday.holiday_date)
			.where((Holiday.weekly_off == 1) & (Holiday.parent == holiday_list) & (Holiday.holiday_date.between(start_date, end_date)))
			.orderby(Holiday.holiday_date)
        )
	else:
		query = (
			frappe.qb.from_(Holiday)
			.select(Holiday.holiday_date)
			.where((Holiday.parent == holiday_list) & (Holiday.holiday_date.between(start_date, end_date)))
			.orderby(Holiday.holiday_date)
		)
		if skip_weekly_offs:
			query = query.where(Holiday.weekly_off == 0)
			
	return query.run(pluck=True)