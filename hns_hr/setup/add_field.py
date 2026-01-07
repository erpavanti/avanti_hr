from hns_common.utils.utils import add_doctype_field

def add_new_field():
    add_doctype_field("Employee Attendance Tool",{"fieldname": "skip_today_weekoff","fieldtype": "Check","label": "Skip Today Weekoff","insert_after":"company"})
    add_doctype_field("Employee Attendance Tool",{"fieldname": "attendance_category","fieldtype": "Data","label": "Attendance Category","insert_after":"department"})
    add_doctype_field("Employee Attendance Tool",{"fieldname": "attendance_remark","fieldtype": "Data","label": "Attendance Remark","insert_after":"branch"})
    add_doctype_field("Employee Attendance Tool",{"fieldname": "department_category","fieldtype": "Link","options" : "Department Category","label": "Department Category","insert_after":"attendance_category"})