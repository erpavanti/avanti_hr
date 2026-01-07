import frappe
from frappe import _
from hrms.hr.utils import validate_active_employee
from frappe.utils import getdate

from hrms.hr.doctype.attendance_request.attendance_request import (
    AttendanceRequest as _AttendanceRequest
)

class AttendanceRequest(_AttendanceRequest):
    def validate(self):
        validate_active_employee(self.employee)
        self.validate_half_day()
        self.validate_request_overlap()
        # validate_dates(self, self.from_date, self.to_date)
        
        date_of_joining, relieving_date = frappe.db.get_value(
            "Employee", self.employee, ["date_of_joining", "relieving_date"]
        )
        if getdate(self.from_date) > getdate(self.to_date):
            frappe.throw(_("To date can not be less than from date"))
        elif date_of_joining and getdate(self.from_date) < getdate(date_of_joining):
            frappe.throw(_("From date can not be less than employee's joining date"))
        elif relieving_date and getdate(self.to_date) > getdate(relieving_date):
            frappe.throw(_("To date can not greater than employee's relieving date"))
        # elif getdate(self.from_date) > getdate(nowdate()):
        #     frappe.throw(_("Future dates not allowed"))