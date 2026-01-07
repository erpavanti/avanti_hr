import frappe
from frappe.utils import getdate, add_to_date, get_first_day

def execute():
    upto_date = getdate()
    from_date = add_to_date(get_first_day(upto_date), months=-2)
    valid_date = from_date
    employee_list = frappe.db.get_all("Employee", filters={
        'status':"Active"
    }, fields=['name'])
    active_employees = []

    while valid_date <= upto_date:
        for emp in employee_list:
            active_employees.append({
                emp.name : valid_date
            })
        valid_date =  add_to_date(valid_date, days=1)

    if active_employees:
        for record in active_employees:
            key_employee = next(iter(record))
            key_date = record[key_employee]

            checkin_query = f"""SELECT name, time FROM `tabEmployee Checkin`
                        WHERE employee='{key_employee}'
                        AND time >= '{key_date}'
                        ORDER BY time asc
                        LIMIT 1
                    """
            checkin_record = frappe.db.sql(checkin_query, as_dict=1)
            if checkin_record:
                try:
                    checkin_doc = frappe.get_doc("Employee Checkin", checkin_record[0].name)
                    checkin_doc.custom_hns_log_type = "First In"
                    checkin_doc.save()
                except:
                    checkin_doc = frappe.get_doc("Employee Checkin", checkin_record[0].name)
                    if not frappe.db.exists("Employee Checkin", {
                        'employee' : checkin_doc.employee,
                        'time' : add_to_date(checkin_doc.time, seconds=1)
                    }):
                        checkin_doc.time = add_to_date(checkin_doc.time, seconds=1)
                        checkin_doc.save()
                    else:
                        continue