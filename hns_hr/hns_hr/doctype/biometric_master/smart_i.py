import requests
import json
import frappe

def post_requests(url,from_date,to_date,_auto,emp_id=None):
    
    if isinstance(_auto,str):
        _auto = json.loads(_auto)
    
    psw = frappe.utils.now_datetime().strftime("%d%m%Y%H")        
    
    payload = {
        "StartDateTime":from_date,
        "EndDateTime":to_date
    }
    
    headers = {
        'Content-Type': 'application/json'
    }

    response = requests.post(url,headers=headers,json=payload,auth=(_auto["username"],psw))
    
    if response.status_code == 200:
        try:
            if response.text:
                data = response.text.replace("null",'""').replace('{"Result":"{"','{"Result":{"').replace('""}}"}','""}}}')
                return data
            else:
                frappe.log_error("Smart i API Response 200",response.text)
        except Exception:
            frappe.log_error("Smart i API Json Load Isuue",response.text)
    else:
        frappe.log_error("Smart i API Error",response.reason)
        return {}
    