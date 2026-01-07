import frappe
from frappe.utils.data import flt

def before_submit(self,method):
    if self.shift:
        shift = frappe.get_doc("Shift Type",self.shift)
        start_time = shift.start_time
        end_time = shift.end_time

        difference_seconds = end_time.total_seconds() - start_time.total_seconds()

        shift_time = difference_seconds / 3600.0        

        if self.working_hours == 0:
            self.working_hours = shift_time
        
        if shift_time <= flt(self.working_hours):
            ot_hours = frappe.db.get_value("Hns Employee Checkin Summary",{
                'employee_code' : self.employee,
                'date': self.attendance_date  
            },"approved_overtime_hours")
            self.custom_overtime_hours = ot_hours
            self.working_hours = shift_time
        else:
            self.custom_overtime_hours = 0

def on_cancel(self,method):
    if frappe.db.exists("Hns Employee Checkin Summary", {'attendance_id':self.name}):
        frappe.db.set_value("Hns Employee Checkin Summary", {'attendance_id':self.name}, "attendance_id", '')