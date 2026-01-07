from hrms.hr.doctype.leave_application.leave_application import (
    LeaveApplication as _LeaveApplication
)

import frappe
from frappe import _

# class AttendanceAlreadyMarkedError(frappe.ValidationError):
# 	pass

class LeaveApplication(_LeaveApplication):
	def validate_attendance(self):
		attendance = frappe.db.sql(
			"""select name from `tabAttendance` where employee = %s and (attendance_date between %s and %s)
					and status = 'Present' and docstatus = 1""",
			(self.employee, self.from_date, self.to_date),
		)
		# if attendance:
		# 	frappe.throw(
		# 		_("Attendance for employee {0} is already marked for this day").format(self.employee),
		# 		AttendanceAlreadyMarkedError,
		# 	)