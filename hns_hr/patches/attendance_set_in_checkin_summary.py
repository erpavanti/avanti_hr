import frappe

def execute():
    if frappe.db.count('Hns Employee Checkin Summary') > 0:
        frappe.db.sql("""UPDATE `tabHns Employee Checkin Summary` as t1
                            LEFT JOIN `tabAttendance` as t2 ON t1.employee_code=t2.employee and t1.date=t2.attendance_date and t2.docstatus=1
                            SET t1.attendance_id=t2.name,
                            t2.working_hours=t1.present_hours,
                            t2.custom_overtime_hours=t1.approved_overtime_hours
                            WHERE t1.attendance_id IS NULL
                            and t2.name IS NOT NULL
                        """)
        frappe.db.commit()