# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt


import frappe
from hns_common_report.utils.report_common_report_func import hns_common_report_fun

def execute(filters=None):
    columns, data = [], []
    
    def create_cols(fld_name, fld_label, fld_type, align, width, precision=2, fld_opt=''):
        return [{
            'fieldname': fld_name,
            'label': frappe._(fld_label),
            'fieldtype': str(fld_type),
            'align': align,
            'width': width,
            'precision': precision,
            'options': fld_opt
        }]
    
    columns += create_cols("employee_name", "Employee", 'data', 'left', 150)
    columns += create_cols("date", "Date", 'date', 'left', 120)
    columns += create_cols("log_type", "Log Type", 'data', 'left', 120)
    columns += create_cols("first_in", "First In", 'time', 'right', 120)
    columns += create_cols("last_out", "Last Out", 'time', 'right', 120)
    columns += create_cols("late_in", "Late In", 'Float', 'right', 120)
    columns += create_cols("early_out", "Early Out", 'Float', 'right', 120)
    columns += create_cols("present_hours", "Present Hours", 'Float', 'right', 120)
    columns += create_cols("short_min", "Short Min", 'Float', 'right', 120)
    columns += create_cols("overtime_hours", "Requested Overtime", 'Float', 'right', 120)
    columns += create_cols("actual_overtime_hours", "Actual Overtime", 'Float', 'right', 120)
    columns += create_cols("approved_overtime_hours", "Approved Overtime", 'Float', 'right', 120)

    filt_fdat = filters.get("from_date")
    filt_tdat = filters.get("upto_date")
    filt_employee = filters.get("employee")

    if filt_employee:
        hns_common_report_fun.hns_emp_checkin_summary(filt_fdat, filt_tdat, "", filt_employee)
    else:
        hns_common_report_fun.hns_emp_checkin_summary(filt_fdat, filt_tdat)

    summary_fields = [
        "employee_code", "employee_name",
        "date", "log_type",
        "first_in", "last_out",
        "late_in", "early_out",
        "present_hours", "short_min",
        "overtime_hours", "actual_overtime_hours",
        "approved_overtime_hours"
    ]
    summary_filter = {
		"date" : ['between', [filt_fdat, filt_tdat]],
		"employee_code" : filt_employee
	}
    
    data = frappe.get_all("Hns Employee Checkin Summary",filters=summary_filter, fields=summary_fields, order_by='date asc, employee_code asc')

    return columns, data
