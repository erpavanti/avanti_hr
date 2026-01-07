import frappe
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import add_parameter

@frappe.whitelist()
def add_para():
    add_parameter("Employee","","Confirmation_date_days","180","Confirmation Date will calculate from Date of Joining + Days in this parameter")
    add_parameter("Employee","","Notice_no_of_days","30","Notice (days) will set as this parameters value")
    add_parameter("Employee","","Birthday_Email_Temp","","Birthday Reminder Email will be send based on Email Template Selected Here")
    add_parameter("Salary Slip","","Only_Exclude_WeeklyOff_in_SalarySlip","False","When This Parameter is True then while creating Salary Slip Working Days will Excludes Weekly Offs Only not Festivals or Holidays")
    add_parameter("Hns Payroll Parameters","","attendance_status","Present, Absent, On Leave, Quarter Day, Half Day, Three Fourth Day, Work From Home","These are the Attendance Status, Add new to get this in Hns Payroll Parameter")
    add_parameter("Hns Manual Payroll","","Earning Deduction Base On Salary Structure","False","Earning Deduction Base On Salary Structure")
    add_parameter("Hns Manual Payroll","","Set Filter in Payroll","","This parameter is for set filter in Manual Payroll")
    add_parameter("Hns Manual Payroll","","Employee wise JV Post","True","Employee wise JV Post")