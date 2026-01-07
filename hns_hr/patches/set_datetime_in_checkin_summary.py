import frappe

def execute():
    if frappe.db.count('Hns Employee Checkin Summary') > 0:
        # First In Datetime Update Query
        frappe.db.sql("""UPDATE `tabHns Employee Checkin Summary` SET first_in_datetime = CONCAT(date," ",first_in)
                        WHERE first_in IS NOT NULL
                    """)
        frappe.db.commit()
        
        # Last Out Datetime Update Query
        frappe.db.sql("""UPDATE `tabHns Employee Checkin Summary` SET last_out_datetime = CONCAT(date," ",last_out)
                        WHERE last_out IS NOT NULL
                    """)
        frappe.db.commit()