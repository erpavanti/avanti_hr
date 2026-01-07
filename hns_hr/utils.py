import frappe

@frappe.whitelist()
def get_year_list():
    res = frappe.db.sql("""SELECT DISTINCT year
        FROM (
            SELECT YEAR(year_start_date) AS year FROM `tabFiscal Year`
            UNION ALL
            SELECT YEAR(year_end_date) AS year FROM `tabFiscal Year`
        ) AS years
        ORDER BY year DESC""",pluck="year")
    return res