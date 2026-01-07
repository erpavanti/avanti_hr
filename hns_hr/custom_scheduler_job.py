import frappe
from frappe.utils import getdate
from datetime import timedelta
from hns_hr.custom_shift_type import employee_checkin
from hns_common_report.utils.report_common_report_func import hns_common_report_fun

def shift_time_set_in_checkin():
    shifts_list = frappe.get_all("Shift Type")
    if shifts_list:
        for shift in shifts_list:
            employee_checkin(shift.name)

def hns_employee_ot_request():
    current_date = getdate()
    yesterday_date = current_date - timedelta(days=1)
    summary_fields = [
        "name",
        "employee_code", "employee_name",
        "date", "log_type", "shift",
        "first_in", "last_out",
        "late_in", "early_out",
        "present_hours", "short_min",
        "overtime_hours", "actual_overtime_hours",
        "approved_overtime_hours"
    ]
    summary_filter = {
        "date" : ['between', [yesterday_date, current_date]]
    }
    checkin_summary_data = frappe.get_all("Hns Employee Checkin Summary",filters=summary_filter, fields=summary_fields, order_by='date asc, employee_code asc')
    if checkin_summary_data:
        for record in checkin_summary_data:            
            ot_request_filter = {
                'employee_code' : record.get('employee_code'),
                'posting_date' : record.get('date')
            }
            if frappe.db.exists("Hns Request Details", ot_request_filter):
                actual_ot_hours = record.get('actual_overtime_hours')
                frappe.db.set_value("Hns Request Details", ot_request_filter,"actual_overtime_hours", actual_ot_hours)
                frappe.db.commit()

def hns_employee_summary():
    current_date = getdate()
    yesterday_date = current_date - timedelta(days=1)
    hns_common_report_fun.hns_emp_checkin_summary(str(yesterday_date), str(current_date),"", "")
    # hns_common_report_fun.hns_emp_checkin_summary(str(yesterday_date), str(current_date))

def hns_employee_summary_daily():
    current_date = getdate()
    yesterday_date = current_date - timedelta(days=1)
    # hns_common_report_fun.hns_emp_checkin_summary(str(yesterday_date), str(current_date),"", "", 1)
    hns_common_report_fun.hns_emp_checkin_summary(str(yesterday_date), str(current_date),"", "")