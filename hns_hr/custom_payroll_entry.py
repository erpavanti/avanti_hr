import frappe
from frappe.utils.data import flt
from frappe.utils import date_diff, time_diff

@frappe.whitelist()
def Get_Checkin_Summary(employee,start_date,end_date):
    if employee:
        employee_details = frappe.db.get_value("Employee", {'name': employee}, [
            "name", "default_shift"
        ], as_dict=1)
        monthly_shift_hours = 1

        query = f"""SELECT t1.employee_code
                    ,sum(t1.present_hours) as total_present_hours
                    ,sum(t1.approved_overtime_hours) as total_approved_overtime_hours
                    ,sum(HOUR(TIMEDIFF(t2.end_time, t2.start_time))) AS total_shift_hours
                    FROM `tabHns Employee Checkin Summary` as t1
                    LEFT JOIN `tabShift Type` as t2 ON t1.shift = t2.name and t1.log_type != "Absent"
                    WHERE t1.employee_code='{employee}'
                    and t1.date between '{start_date}' and '{end_date}'
                    GROUP BY t1.employee_code
                """
        checkin_data = frappe.db.sql(query, as_dict=1)

        if employee_details.default_shift:
            shift_details = frappe.db.get_value("Shift Type",{'name':employee_details.default_shift}, [
                "start_time", "end_time"
            ], as_dict=1)
            
            shift_time = time_diff(shift_details.end_time, shift_details.start_time)
            total_shift_seconds = shift_time.total_seconds()
            total_shift_hours = total_shift_seconds / 3600
            number_of_days = date_diff(end_date, start_date)
            monthly_shift_hours = flt(total_shift_hours) * (int(number_of_days) + 1)

        if checkin_data:
            for record in checkin_data:
                record['monthly_shift_hours'] = monthly_shift_hours

        return checkin_data

@frappe.whitelist()
def Get_Monthly_Hours(employee,start_date,end_date):
    if employee:
        shift_hours = frappe.db.sql(
            f"""
            WITH RECURSIVE dates_cte AS (
                SELECT CAST('{start_date}' AS DATE) AS date
                UNION ALL
                SELECT date + INTERVAL 1 DAY
                FROM dates_cte
                WHERE MONTH(date) = MONTH('{start_date}')
                )
            SELECT t1.date
            ,t3.employee
            ,HOUR(TIMEDIFF(t3.end_time, t3.start_time)) AS shift_duration_hours
            ,SUM(HOUR(TIMEDIFF(t3.end_time, t3.start_time))) AS total_shift_hours
            FROM dates_cte as t1
            LEFT JOIN (
                SELECT c1.name as employee
                ,c2.attendance_date
                ,c3.name
                ,c3.start_time
                ,c3.end_time
                FROM `tabEmployee` as c1
                LEFT JOIN `tabAttendance` as c2 ON c1.name=c2.employee
                LEFT JOIN `tabShift Type` as c3 ON c2.shift=c3.name
                WHERE c1.name='{employee}'
                ORDER BY c2.attendance_date desc
                LIMIT 1
                ) as t3 ON 1=1
            WHERE MONTH(date) = MONTH('{start_date}')
            """.format(
                employee=employee,
                start_date=start_date,
                end_date=end_date
            ),
            as_dict=1
        )
        return shift_hours

@frappe.whitelist()
def Get_Shift_Hours(employee,start_date,end_date):
    if employee:
        shift_hours = frappe.db.sql(
            f"""
                SELECT 
                    t1.name as employee
                    ,HOUR(TIMEDIFF(t3.end_time, t3.start_time)) AS shift_duration_hours
                    ,SUM(HOUR(TIMEDIFF(t3.end_time, t3.start_time))) AS total_shift_hours
                FROM `tabEmployee` as t1
                LEFT JOIN `tabAttendance` as t2 ON t1.name=t2.employee
                LEFT JOIN `tabShift Type` as t3 ON t2.shift=t3.name
                WHERE t1.employee='{employee}'
                AND t2.attendance_date between '{start_date}' and '{end_date}'
            """.format(
                employee=employee,
                start_date=start_date,
                end_date=end_date
            ),
            as_dict=1
        )
        return shift_hours
