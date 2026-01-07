import frappe
from datetime import datetime

@frappe.whitelist()
def employee_checkin(shift_type):
    data = frappe.get_all("Employee Checkin",{"Shift":shift_type,"shift_start": ("is", "not set")},["name","shift_start","shift_end"])

    start_time = frappe.db.get_value('Shift Type', {'name':shift_type}, 'start_time')
    end_time = frappe.db.get_value('Shift Type', {'name':shift_type}, 'end_time')

    index = 0
    for row in data:
        time = frappe.db.get_value('Employee Checkin', {'name':row.name}, 'time')
        combined_start_datetime = datetime.combine(time.date(), datetime.min.time()) + start_time
        combined_end_datetime = datetime.combine(time.date(), datetime.min.time()) + end_time

        if combined_start_datetime!= row.shift_start or combined_end_datetime != row.shift_end:
            index = index + 1
            frappe.db.set_value('Employee Checkin', row.name , {
                'shift_actual_start': combined_start_datetime,
                'shift_start': combined_start_datetime,
                'shift_actual_end': combined_end_datetime,
                'shift_end': combined_end_datetime
            },update_modified=False)
            # frappe.db.commit()

    return index