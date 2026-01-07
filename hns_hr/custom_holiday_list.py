import frappe
import json
from datetime import datetime
from frappe.utils.data import flt

@frappe.whitelist()
def get_holidays(holidays,week_of_month):
    child = json.loads(holidays)
    week = json.loads(week_of_month)
    new_holidays = []

    for i in child:
        for w in week:
            date_str = i['holiday_date']
            date_object = datetime.strptime(date_str, '%Y-%m-%d')
            month_name = date_object.strftime('%B')
            month_no = date_object.month
            week_number_within_month = (date_object.day - 1) // 7 + 1
            
            if flt(w['weeks_of_month']) == week_number_within_month:
                
                new_holidays.append({
                    "holiday_date": i['holiday_date'],
                    "description": i['description'],
                    "weekly_off": i['weekly_off']
                })

    return new_holidays