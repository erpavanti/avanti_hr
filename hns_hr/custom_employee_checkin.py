import frappe
from frappe.utils import add_days, getdate, get_timedelta, time_diff_in_seconds, time_diff_in_hours, get_datetime
from frappe import _


def before_save(doc, method):
    if doc.employee:
        entry_time = doc.time
        date_part = getdate(entry_time)
        time_part = get_timedelta(entry_time)
        doc.custom_punch_date = date_part
        doc.custom_punch_time = time_part

@frappe.whitelist()        
def emp_chk_in_time_second(doc):
    if isinstance(doc, str):
        doc = frappe.parse_json(doc)
        # print("line 16",doc.employee)
    chk_name = frappe.db.sql(f"""
        SELECT name,time
        FROM `tabEmployee Checkin`
        WHERE employee = '{doc.employee}'
        AND DATE_FORMAT(time, '%Y-%m-%d %H:%i') = '{get_datetime(doc.time).strftime("%Y-%m-%d %H:%M")}'
        AND name != '{doc.name}'
        LIMIT 1;
        """,as_dict=1
    )
    if chk_name and len(chk_name)>0:
        return chk_name[0].name
    return ""

def on_update(doc, method):

    if doc.employee:
        employee_details = frappe.db.get_value("Employee", doc.employee, [
            "name", "default_shift"
        ], as_dict=1)
        entry_time = doc.time
        
        if employee_details.default_shift:
            date_part = getdate(entry_time)
            conditions = "1=1"
            
            if ("dynamic" in employee_details.default_shift.lower() or "dyn" in employee_details.default_shift.lower()):
                conditions = conditions + f""" and t1.custom_shift_category='{employee_details.default_shift}'"""
                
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
                conditions = conditions + f" and t1.name='{employee_details.default_shift}'"
                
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
            # print("Line 99:", st_query)
            shift_sql = frappe.db.sql(st_query, as_dict=1)
            # print("Line 101:", shift_sql)
            if shift_sql:
                # for field, value in shift_sql[0].items():
                #     doc.db_set(field, value, update_modified=False)

                from_date = doc.shift_actual_start # shift_sql[0].shift_actual_start
                upto_date = doc.shift_actual_end #shift_sql[0].shift_actual_end
                shift_start = doc.shift_start #shift_sql[0].shift_start
                shift_end = doc.shift_end #shift_sql[0].shift_end
                shift_type = doc.shift #shift_sql[0].shift
                # shift_type = shift_sql[0].shift
                # print("Line 112:", shift_type)
                checkin_query = f"""SELECT t1.name, t1.time,
                                    t1.log_type
                                    FROM `tabEmployee Checkin` as t1
                                    WHERE t1.employee='{doc.employee}'
                                    and t1.shift = '{shift_type}'
                                    and (t1.time BETWEEN '{doc.shift_actual_start}' and '{doc.shift_actual_end}')
                                    ORDER BY t1.time asc
                                """
                                # and (t1.time BETWEEN '{from_date}' and '{upto_date}')
                checkin_data = frappe.db.sql(checkin_query, as_dict=1)
                # print("Line no 123 : ", checkin_query)
                if checkin_data:
                    index = 0
                    no_of_records = len(checkin_data)
                    first_in = get_datetime()
                    last_out = get_datetime()
                    mid_out = get_datetime()
                    late_in_min = 0
                    early_out_min = 0
                    delta_mins = 0
                    total_delta_mins = 0

                    for record in checkin_data:
                        index = index+1
                        record_entry_time = record.time
                        record_date_part = getdate(record_entry_time)
                        record_time_part = get_timedelta(str(record_entry_time))
                        if index == 1:
                        # if index == 1 and record.log_type == 'IN':
                            mid_out = get_datetime()
                            first_in = record.time
                            late_in_min = round(float(time_diff_in_seconds(record.time, shift_start))/60)
                            args = frappe._dict(
                                custom_punch_date = record_date_part,
                                custom_punch_time = record_time_part,
                                custom_hns_log_type= 'First In',
                                custom_late_in_mins= late_in_min,
                                custom_present_hours= 0,
                                custom_present_mins= 0,
                                custom_delta_mins= 0
                            )
                            update_checkin(doc.employee, record.name, args)
                        elif index == no_of_records:
                        # elif index == no_of_records and record.log_type == 'OUT':
                            last_out = record.time
                            early_out_min = round(float(time_diff_in_seconds(shift_end, record.time))/60)
                            present_hours = time_diff_in_hours(last_out, first_in)
                            present_min = round(float(time_diff_in_seconds(last_out, first_in))/60)
                            args = frappe._dict(
                                custom_punch_date = record_date_part,
                                custom_punch_time = record_time_part,
                                custom_hns_log_type= 'Last Out',
                                custom_early_out_mins= early_out_min,
                                custom_present_hours= present_hours,
                                custom_present_mins= present_min,
                                custom_late_in_mins= late_in_min,
                                custom_delta_mins= total_delta_mins
                            )
                            update_checkin(doc.employee, record.name, args)
                            late_in_min = 0
                        elif (index % 2) == 0: #record.log_type == 'OUT':
                            mid_out = record.time
                            args = frappe._dict(
                                custom_punch_date = record_date_part,
                                custom_punch_time = record_time_part,
                                custom_hns_log_type= 'Mid Out',
                                custom_present_hours= 0,
                                custom_present_mins= 0,
                            )
                            update_checkin(doc.employee, record.name, args)
                        elif (index % 2) == 1: #record.log_type == 'IN':
                            delta_mins = round(float(time_diff_in_seconds(record.time, mid_out))/60)
                            args = frappe._dict(
                                custom_punch_date = record_date_part,
                                custom_punch_time = record_time_part,
                                custom_hns_log_type= 'Mid In',
                                custom_delta_mins= delta_mins,
                                custom_present_hours= 0,
                                custom_present_mins= 0,
                            )
                            total_delta_mins += delta_mins
                            update_checkin(doc.employee, record.name, args)
                    doc.reload()
        elif not employee_details.default_shift:
            frappe.msgprint(f"Default Shift Missing in Employee : <b>{doc.employee}</b>")

def update_checkin(employee, record_id, args):
    if employee and record_id and args:
        field_set = ""
        for field, value in args.items():
            if not field_set:
                field_set += f" SET {field}='{value}'"
            elif field_set:
                field_set += f" ,{field}='{value}'"
        update_query = f"""UPDATE `tabEmployee Checkin` {field_set} WHERE name='{record_id}' and employee='{employee}' """
        frappe.db.sql(update_query)