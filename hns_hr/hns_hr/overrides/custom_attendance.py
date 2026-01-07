# import frappe
from hrms.hr.doctype.attendance.attendance import (
    Attendance as _Attendance
)
from hrms.hr.utils import (
	validate_active_employee,
)

class Attendance(_Attendance):
    def validate(self):
        from erpnext.controllers.status_updater import validate_status
        validate_status(self.status, [
            "Present", "Absent", "On Leave", "Half Day", "Work From Home", "Quarter Day", "Three Fourth Day"
        ]) # Extra Attendance Status added by Nakib for Quarter Day & Three Fourth Day (20-01-2025)
        validate_active_employee(self.employee)
        self.validate_attendance_date()
        self.validate_duplicate_record()
        self.validate_overlapping_shift_attendance()
        self.validate_employee_status()
        self.check_leave_record()