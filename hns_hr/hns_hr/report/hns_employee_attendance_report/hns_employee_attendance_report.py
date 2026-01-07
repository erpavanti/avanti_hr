# Copyright (c) 2023, HNS and contributors
# For license information, please see license.txt

# import frappe

import frappe
from frappe import _
from frappe.utils	import flt
from frappe.utils import date_diff
from datetime import datetime, timedelta

def execute(filters=None):
	columns=get_columns(filters)
	conditions = get_conditions(filters)
	data = get_data(conditions, filters)
	return columns, data
	
def get_columns(filters):
	columns=[]
	columns.extend(
		[
		{
		  	"label": _("Employee Code"),
		  	"fieldname": "employeecode",
		  	"fieldtype": "Data",
		  	"width":130
		},
		{
		  	"label": _("Employee Name"),
		  	"fieldname": "employeename",
		  	"fieldtype": "Data",
		  	"width":200
		},
		{
		  	"label": _("Date"),
		  	"fieldname": "date",
		  	"fieldtype": "Date",
		  	"width":110
		},
  		{
		  	"label": _("First In Time"),
		  	"fieldname": "first_in_time",
		  	"fieldtype": "Data",
		  	"width":150
		},
  		{
		  	"label": _("Last Out Time"),
		  	"fieldname": "last_out_time",
		  	"fieldtype": "Data",
		  	"width":150
		},
		{
		  	"label": _("Duration"),
		  	"fieldname": "total_hours",
		  	"fieldtype": "Data",
		  	"width":110
		},
		{
				"label": _("Remarks"),
				"fieldname": "remarks",
				"fieldtype": "Data",
				"width": 150
		},
		{
				"label": _("Hns Reason"),
				"fieldname": "reasons",
				"fieldtype": "Data",
				"width": 150
		},
	])
	if filters.get("employee"):
		columns=[
			{
			  	"label": _("Date"),
			  	"fieldname": "date",
			  	"fieldtype": "Date",
			  	"width":110
			},
  			{
			  	"label": _("First In Time"),
			  	"fieldname": "first_in_time",
			  	"fieldtype": "Data",
			  	"width":150
			},
  			{
			  	"label": _("Last Out Time"),
			  	"fieldname": "last_out_time",
			  	"fieldtype": "Data",
			  	"width":150
			},
			{
			  	"label": _("Duration"),
			  	"fieldname": "total_hours",
			  	"fieldtype": "Data",
			  	"width":110
			},
			{
				"label": _("Status"),
				"fieldname": "status",
				"fieldtype": "Data",
				"width": 110,
			},
			{
				"label": _("Remarks"),
				"fieldname": "remarks",
				"fieldtype": "Data",
				"width": 150
			},
			{
				"label": _("Hns Reason"),
				"fieldname": "reasons",
				"fieldtype": "Data",
				"width": 150
			},
			]

	return columns
	
def validate_filters(filters):
	from_date, to_date = filters.get("from_date"), filters.get("to_date")

	if not from_date and to_date:
		frappe.throw(_("From and To Dates are required."))
	elif date_diff(to_date, from_date) < 0:
		frappe.throw(_("To Date cannot be before From Date."))

	return validate_filters

def get_conditions(filters):
	conditions = ""
	if filters.get("from_date") and filters.get("to_date"):
		conditions += " and DATE(b.time) between %(from_date)s and %(to_date)s"
	if filters.get("company"):
		conditions += " and a.company = %(company)s"
	if filters.get("employee"):
		conditions += " and b.employee = %(employee)s"
	
	return conditions

def get_all_dates(filters):
	start_date = datetime.strptime(filters.get("from_date"),'%Y-%m-%d')
	end_date = datetime.strptime(filters.get("to_date"), '%Y-%m-%d')
	all_dates = []
	current_date = start_date
	while current_date <= end_date:
		all_dates.append(current_date.strftime("%Y-%m-%d"))
		# formatted_date = (current_date.strftime("%Y-%m-%d"))
		# all_dates[formatted_date] +=1
		current_date += timedelta(days=1)
    
	return all_dates

def get_holiday_list(filters):
	employee = filters.get("employee")
	start_date = datetime.strptime(filters.get("from_date"),'%Y-%m-%d')
	end_date = datetime.strptime(filters.get("to_date"), '%Y-%m-%d')
	holiday_list=[]
	holiday_list = frappe.db.sql(
	"""
	SELECT 
    	DATE(a.holiday_date) as date,
    	a.description as remarks,
		IF(a.weekly_off = 1,'WO','PH') as status	
	FROM `tabHoliday` AS a
	LEFT JOIN `tabEmployee` AS b on a.parent = b.holiday_list
	WHERE
		DATE(a.holiday_date) between '{start_date}' and '{end_date}'
		AND b.employee = '{employee}'
	ORDER BY
    	a.holiday_date
		""".format(start_date=start_date, end_date=end_date, employee=employee),
		filters,
		as_dict=1
	)

	return holiday_list

def get_attendance_request_list(filters):
	attendance_request_list = []
	employee = filters.get("employee")
	start_date = datetime.strptime(filters.get("from_date"),'%Y-%m-%d')
	end_date = datetime.strptime(filters.get("to_date"), '%Y-%m-%d')
	attendance_request_list = frappe.db.sql(
		"""
	WITH RECURSIVE DateSeries AS (
    SELECT MIN(%(from_date)s) AS DateValue, MAX(%(to_date)s) AS EndDate
    FROM `tabLeave Application`
    UNION ALL
    SELECT DateValue + INTERVAL 1 DAY, EndDate
    FROM DateSeries
    WHERE DateValue + INTERVAL 1 DAY <= EndDate
)

SELECT
    CAST(ds.DateValue AS DATE) AS date,
    IF(a.explanation IS NOT NULL, a.explanation, "Present") AS remarks,
    a.reason AS status
FROM 
    DateSeries ds
JOIN 
    `tabAttendance Request` AS a
ON 
    ds.DateValue BETWEEN a.from_date AND a.to_date
WHERE
	1=1
	# a.from_date between '{start_date}' and '{end_date}'
	# and a.to_date between '{start_date}' and '{end_date}'
    and a.employee = '{employee}'
ORDER BY 
    ds.DateValue;

		""".format(start_date=start_date, end_date=end_date, employee=employee),
		filters,
		as_dict=1
	)

	return attendance_request_list

def get_leave_status(remarks_list):
	abbreviated_remarks = []
	for remark in remarks_list:
		words = remark.split()
		abbreviated_words = [word[0].upper() for word in words]
		abbreviated_remark = ''.join(abbreviated_words)
		abbreviated_remarks.append(abbreviated_remark)
		
	return abbreviated_remarks

def get_leave_list(filters):
	abbreviated_remarks = []
	employee = filters.get("employee")
	start_date = datetime.strptime(filters.get("from_date"),'%Y-%m-%d')
	end_date = datetime.strptime(filters.get("to_date"), '%Y-%m-%d')
	leave=[]
	leave = frappe.db.sql(
	"""
	WITH RECURSIVE DateSeries AS (
    SELECT MIN(%(from_date)s) AS DateValue, MAX(%(to_date)s) AS EndDate
    FROM `tabLeave Application`
    UNION ALL
    SELECT DateValue + INTERVAL 1 DAY, EndDate
    FROM DateSeries
    WHERE DateValue + INTERVAL 1 DAY <= EndDate
)

SELECT
    CAST(ds.DateValue AS DATE) AS date,
    a.leave_type AS remarks,
    IF(a.half_day = 1, 'HF', '') AS status
FROM 
    DateSeries ds
JOIN 
    `tabLeave Application` AS a
ON 
    ds.DateValue BETWEEN a.from_date AND a.to_date
WHERE
	1=1
	# a.from_date between '{start_date}' and '{end_date}'
	# and a.to_date between '{start_date}' and '{end_date}'
    and a.employee = '{employee}'
ORDER BY 
    ds.DateValue;

		
		""".format(start_date=start_date, end_date=end_date, employee=employee),
		filters,
		as_dict=1
	)
	# Abbreviate the remarks
	remarks_list = [row["remarks"] for row in leave]
	abbreviated_remarks = get_leave_status(remarks_list)

    # Update the status with the abbreviated remarks
	for i in range(len(leave)):
		if leave[i]["status"] == "":
			leave[i]["status"] = abbreviated_remarks[i]

	return leave

def get_data(conditions, filters):
	data=[]
	dates = get_all_dates(filters)
	data1 = []
	data=frappe.db.sql(
	"""
	SELECT
    a.employee AS employeecode,
    a.employee_name AS employeename,
    DATE(b.time) as date,
	IF(b.time, 'P', 'A') as status,
	IF(b.time, 'Present', 'Absent') as remarks,
    MIN(DATE_FORMAT(b.time, '%%T')) AS first_in_time,
    MAX(DATE_FORMAT(b.time, '%%T')) AS last_out_time,
    DATE_FORMAT(TIMEDIFF(MAX(b.time),MIN(b.time)), '%%H:%%i') as total_hours,
	GROUP_CONCAT(
        DISTINCT CASE
            WHEN b.log_type NOT IN ('Nothing') THEN b.custom_hns_reason_details
            ELSE NULL
        END
        ORDER BY b.time ASC
        SEPARATOR ', '
    ) AS reasons
FROM
    `tabEmployee` AS a
LEFT JOIN
    `tabEmployee Checkin` AS b ON a.name = b.employee
WHERE
    1=1 
	{conditions}
GROUP BY a.employee, a.employee_name, date
	""".format(
				conditions=conditions
				),
				filters,
				as_dict=1,	
		)
	
	if filters.get("employee"):
		for i in range(date_diff(filters.get("to_date"),filters.get("from_date") )):
			data1.append({"date": dates[i] if i < len(dates) else ""})
			
		fields_to_append = ["first_in_time", "last_out_time", "total_hours", "status", "remarks","reasons"]
		for i in range(len(data1)):
			emp_date = data1[i]["date"]
			matching_emp_record = next((record for record in data if record["date"].strftime('%Y-%m-%d') == emp_date), None)
			for field in fields_to_append:
				if matching_emp_record and matching_emp_record.get(field):
					data1[i][field] = matching_emp_record[field]
				# else:
				# 	if field != "status":  # Exclude "status" from being set to "00:00"
				# 		data1[i]["status"] = "A"
						# if field != "remarks":
							# data1[i]["remarks"] = "Absent"
							# data1[i][field] = "00:00"	

		holiday_list = get_holiday_list(filters)

		holiday_list_append = ["status","remarks"]
		for i in range(len(data1)):
			emp_date = data1[i]["date"]
			matching_emp_record = next((record for record in holiday_list if record["date"].strftime('%Y-%m-%d') == emp_date), None)
			for field in holiday_list_append:
				if matching_emp_record and matching_emp_record.get(field):
					data1[i][field] = matching_emp_record[field]

		leave_list = get_leave_list(filters)
		print("I am a list of leaves", leave_list)
		leave_list_append = ["status", "remarks"]
		for i in range(len(data1)):
			emp_date = data1[i]["date"]
			matching_emp_record = next((record for record in leave_list if str(record["date"]) == emp_date), None)
			for field in leave_list_append:
				if matching_emp_record and matching_emp_record.get(field):
					data1[i][field] = matching_emp_record[field]
		
		attendance_request_list = get_attendance_request_list(filters)
		print("I request an attendance:", attendance_request_list)
		attendance_request_append = ["status", "remarks"]
		for i in range(len(data1)):
			emp_date = data1[i]["date"]
			matching_emp_record = next((record for record in attendance_request_list if str(record["date"]) == emp_date), None)
			for field in attendance_request_append:
				if matching_emp_record and matching_emp_record.get(field):
					data1[i][field] = matching_emp_record[field]

		return data1
	else:
		return data	

	