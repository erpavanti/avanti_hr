import requests
import json
import frappe
	
def post_requests(url,from_date,to_date,_auto,emp_id=None):

    url = f"{url}?action=get;date-range={from_date}000000-{to_date}235959;format=json"
    
    # if emp_id:
    #     url = f"{url}&empCode={emp_id}"
    
    payload = {}
    headers = {"Authorization":_auto.get("Authorization")}

    response = requests.get(url,headers=headers, data=payload)

    if response.status_code == 200:        
        try:
            if response.text:
                return json.loads(response.text)
            else:
                frappe.log_error("Cosec API Response 200",response.text)
        except Exception:
            frappe.log_error("Cosec API Json Load Isuue",response.text)
    else:
        frappe.log_error("Cosec API Error",response.reason)
        return {}