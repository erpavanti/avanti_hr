import requests
import json
	
def post_requests(url,from_date,to_date):

    if url[-1] != "&":
        url = url + '&'
    
    url = f"{url}FromDate={from_date}&ToDate={to_date}"    

    payload = {}
    headers = {}  
    
    response = requests.get(url,headers=headers, data=payload)

    if response.status_code == 200:
        return json.loads(response.text)
    else:
        return []
    
