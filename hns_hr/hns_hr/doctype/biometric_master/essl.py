import requests
import json
	
def post_requests(url,from_date,to_date,device_id,auth,emp_id=None):

    url = f"{url}?startDate={from_date}&endDate={to_date}&deviceId={device_id}"
    
    if emp_id:
        url = f"{url}&empCode={emp_id}"

    payload = {}
    headers = auth
    
    response = requests.get(url,headers=headers, data=payload)

    if response.status_code == 200:
        return json.loads(response.text)
    else:
        return {}