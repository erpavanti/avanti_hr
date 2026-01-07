import frappe

def on_submit(doc,method):
    if doc.status == 'Approved':
        conditions = " and 1=1"
        if doc.half_day:
            conditions += f" and date != '{doc.half_day_date}'"

        checkin_query = f"""SELECT name, employee_code
                            FROM `tabHns Employee Checkin Summary`
                            WHERE employee_code='{doc.employee}'
                            and (date between '{doc.from_date}' and '{doc.to_date}')
                            {conditions}                            
                        """
        checkin_data = frappe.db.sql(checkin_query, as_dict=1)
        if checkin_data:
            for row in checkin_data:
                checkin_doc = frappe.get_doc("Hns Employee Checkin Summary", row.name)
                checkin_doc.log_type = 'Absent'
                checkin_doc.save()
                