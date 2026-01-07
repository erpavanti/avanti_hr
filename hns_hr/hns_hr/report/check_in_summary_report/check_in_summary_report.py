# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt



import frappe

def execute(filters=None):
    columns, data = [], []
    month_mapping = {
        "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
        "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12
    }
    mfilter_month = month_mapping.get(filters.month, 1)
    mfilter_year = filters.year
    mfilter_employee = filters.employee if filters.employee else None

    def create_cols(fieldname, label, fieldtype, align, width):
        return {
            "fieldname": fieldname,
            "label": label,
            "fieldtype": fieldtype,
            "align": align,
            "width": width
        }

    columns += create_cols("employee_code", "Employee", 'Data', 'left', 150),
    columns += create_cols("late_in", "Late In", 'Float', 'right', 120),
    columns += create_cols("early_out", "Early Out", 'Float', 'right', 120),
    columns += create_cols("late_out", "Late Out", 'Float', 'right', 120),
    columns += create_cols("early_in", "Early In", 'Float', 'right', 120),

    employee_filter = f"AND employee_code = '{mfilter_employee}'" if mfilter_employee else ""

    update_query = f"""
        WITH check_summary AS (
            SELECT employee_code, late_in, early_out 
            FROM `tabHns Employee Checkin Summary`
            WHERE MONTH(date) = {mfilter_month}
            AND YEAR(date) = {mfilter_year}
            {employee_filter}
        )
        SELECT 
            employee_code,
            SUM(CASE WHEN late_in > 0 THEN 1 ELSE 0 END) AS late_in,
            SUM(CASE WHEN early_out > 0 THEN 1 ELSE 0 END) AS early_out,
            SUM(CASE WHEN early_out < 0 THEN 1 ELSE 0 END) AS late_out,
            SUM(CASE WHEN late_in < 0 THEN 1 ELSE 0 END) AS early_in
        FROM check_summary
        GROUP BY employee_code
    """

    data = frappe.db.sql(update_query, as_dict=True)

    return columns, data
