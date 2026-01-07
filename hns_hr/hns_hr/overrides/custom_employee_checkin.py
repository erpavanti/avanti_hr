
from hrms.hr.doctype.employee_checkin.employee_checkin import (
    EmployeeCheckin as _EmployeeCheckin,
)

import frappe
from frappe import _
# from frappe.model.document import Document
from frappe.utils import get_datetime, add_days, getdate

from hrms.hr.doctype.shift_assignment.shift_assignment import (
	get_actual_start_end_datetime_of_shift,
)

class EmployeeCheckin(_EmployeeCheckin):
    
    @frappe.whitelist()
    def fetch_shift(self):
        doc = self
        shift_actual_timings = get_actual_start_end_datetime_of_shift(
            self.employee, get_datetime(self.time), True
        )
        # print("Line no 23 : ", shift_actual_timings)
        if shift_actual_timings:
            if (
                shift_actual_timings.shift_type.determine_check_in_and_check_out
                == "Strictly based on Log Type in Employee Checkin"
                and not self.log_type
                and not self.skip_auto_attendance
            ):
                frappe.throw(
                    _("Log Type is required for check-ins falling in the shift: {0}.").format(
                        shift_actual_timings.shift_type.name
                    )
                )
            if not self.attendance:
                ##### Nisha : 26-08-2025 : Dynamic Shift Type then set shift time wise ##### 
                df_shift = shift_actual_timings.shift_type.name
                if "dynamic" in df_shift.lower() or "dyn" in df_shift.lower():
                    shift_sql = get_final_shift(doc, df_shift)
                    if shift_sql:
                        self.shift = shift_sql[0].shift
                else:          
                    self.shift = shift_actual_timings.shift_type.name
                ##### Nisha : 26-08-2025 : Dynamic Shift Type then set shift time wise ##### 
                self.shift_actual_start = shift_actual_timings.actual_start
                self.shift_actual_end = shift_actual_timings.actual_end
                self.shift_start = shift_actual_timings.start_datetime
                self.shift_end = shift_actual_timings.end_datetime
        else:
            df_shift = frappe.get_value("Employee",self.employee,["default_shift"])
            # print("Line no 43 : ", df_shift)
            ##### Nisha : 26-08-2025 : Dynamic Shift Type then set shift time wise ##### 
            if self.shift is None or self.shift == "":
                self.shift = df_shift
            elif "dynamic" in df_shift.lower() or "dyn" in df_shift.lower():
                shift_sql = get_final_shift(doc, df_shift)
                if shift_sql:
                    self.shift = shift_sql[0].shift
            ##### Nisha : 26-08-2025 : Dynamic Shift Type then set shift time wise ##### 

##### Nisha : 26-08-2025 : Dynamic Shift Type then get shift time wise #####  
@frappe.whitelist()         
def get_final_shift(doc, df_shift):
    entry_time = doc.time
    date_part = getdate(entry_time)
    conditions = "1=1"
    
    if ("dynamic" in df_shift.lower() or "dyn" in df_shift.lower()):
        conditions = conditions + f""" and t1.custom_shift_category='{df_shift}'"""
        
        if doc.log_type == "IN":
            conditions = conditions + f""" and ('{doc.time}' BETWEEN
                                            DATE_SUB(CONCAT('{date_part}', ' ', t1.start_time), INTERVAL t1.begin_check_in_before_shift_start_time MINUTE)
                                            and DATE_ADD(CONCAT('{date_part}', ' ', t1.start_time), INTERVAL t1.begin_check_in_before_shift_start_time MINUTE)
                                        )"""
        elif doc.log_type == "OUT":
            conditions=conditions + f""" and ('{doc.time}' BETWEEN
                                            DATE_SUB(
                                                (
                                                    CASE WHEN t1.start_time > t1.end_time and '{doc.log_type}'='IN'
                                                    THEN CONCAT('{add_days(date_part, 1)}', ' ', t1.end_time)
                                                    ELSE CONCAT('{date_part}', ' ', t1.end_time)
                                                    END
                                                ), INTERVAL t1.allow_check_out_after_shift_end_time MINUTE
                                            )
                                            and DATE_ADD(
                                                (
                                                    CASE WHEN t1.start_time > t1.end_time and '{doc.log_type}'='OUT'
                                                    THEN CONCAT('{add_days(date_part, 1)}', ' ', t1.end_time)
                                                    ELSE CONCAT('{date_part}', ' ', t1.end_time)
                                                    END
                                                ), INTERVAL t1.allow_check_out_after_shift_end_time MINUTE
                                            )
                                        )"""
    else:
        conditions = conditions + f" and t1.name='{df_shift}'"
        
    st_query = f"""SELECT t1.name as shift
                    # ,t1.start_time
                    ,(
                        CASE WHEN t1.start_time > t1.end_time and '{doc.log_type}'='OUT'
                        THEN CONCAT('{add_days(date_part, -1)}', ' ', t1.start_time)
                        ELSE CONCAT('{date_part}', ' ', t1.start_time)
                        END
                    ) as shift_start
                    # ,t1.begin_check_in_before_shift_start_time as start_allowance
                    ,DATE_SUB((select shift_start), INTERVAL t1.begin_check_in_before_shift_start_time MINUTE) as shift_actual_start
                    # ,DATE_ADD((select shift_start), INTERVAL t1.begin_check_in_before_shift_start_time MINUTE) as max_shift_start
                    # ,t1.end_time
                    ,(
                        CASE WHEN t1.start_time > t1.end_time and '{doc.log_type}'='IN'
                        THEN CONCAT('{add_days(date_part, 1)}', ' ', t1.end_time)
                        ELSE CONCAT('{date_part}', ' ', t1.end_time)
                        END
                    ) as shift_end
                    # ,t1.allow_check_out_after_shift_end_time as end_allowance
                    # ,DATE_SUB((select shift_end), INTERVAL t1.allow_check_out_after_shift_end_time MINUTE) as min_shift_end
                    ,DATE_ADD((select shift_end), INTERVAL t1.allow_check_out_after_shift_end_time MINUTE) as shift_actual_end
                    FROM `tabShift Type` as t1
                    WHERE {conditions} 
                    LIMIT 1
                """
    # print("Line 117:", st_query)
    shift_sql = frappe.db.sql(st_query, as_dict=1)
    # print("Line 119:", shift_sql)
    if shift_sql:
        return shift_sql
    else:
        return []
##### Nisha : 26-03-2025 : Dynamic Shift Type then get shift time wise #####  
