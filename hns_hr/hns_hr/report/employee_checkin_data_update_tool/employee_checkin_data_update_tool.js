// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.query_reports["Employee Checkin Data Update Tool"] = {
	"filters": [
		{
            fieldname: "from_date",
            label: "From Date",
            fieldtype: "Date",
            default: frappe.datetime.month_start(),
            reqd : 1,
        },
        {
            fieldname: "upto_date",
            label: "Upto Date",
            fieldtype: "Date",
            default: frappe.datetime.get_today(),
            reqd : 1,
        },
        {
            fieldname: "employee",
            label: "Employee",
            fieldtype: "Link",
            options: "Employee",
            reqd : 1,
        },
	]
};
