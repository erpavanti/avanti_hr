import requests
import json
from requests.auth import HTTPDigestAuth
import frappe
from frappe.utils import get_url

def post_requests(url,auth=None,headers=None,data=None,files=None):  

    response = requests.post(url,auth = auth,headers=headers,data=data,files=files)
    return response.status_code,response.text

@frappe.whitelist()
def add_faceimage(empid,faceurl):
    site_url = get_url()
    filters = {
		"disabled":0
	}
    bio_success_msg = ""
    bio_unsuccess_msg = ""
    
    bio_mst = frappe.get_list("Biometric Master",fields=["name"],filters=filters,ignore_ifnull=True)
    for i in bio_mst:
        bio_doc = frappe.get_doc("Biometric Master",i.name)
        if bio_doc.biometric_name.lower() == "hikvision":
            _auto = json.loads(bio_doc.authorization)	
            if bio_doc.items:
                for b in bio_doc.items:            
                    url = bio_doc.url.replace("/ISAPI/AccessControl/AcsEvent?format=json","/ISAPI/Intelligent/FDLib/FaceDataRecord?format=json") + "&devIndex=" + b.device_id
                    # frappe.log_error(f"Error in 31: {url}")
                    payload = {
                        "FDID": "1",
                        "FPID": empid,
                        "faceLibType": "blackFD",
                        "faceURL":f"{site_url}{faceurl}"
                    }
                    files={"FaceInfo": (None, json.dumps(payload), "application/json")}
                    auth = HTTPDigestAuth(_auto["username"],_auto["password"])    
                    statue_code,text = post_requests(url=url,auth=auth,files=files)
                    if statue_code != 200:
                        frappe.log_error(f"Error in Face image Export: {i.name}:{b.device_id}",text)
                        bio_unsuccess_msg += f"{i.name}:{b.device_id}\n"
                    else:
                        frappe.db.set_value("Employee",{"attendance_device_id":empid},"custom_employee_face_add_biometric",frappe.utils.frappe.utils.now_datetime())
                        bio_success_msg += f"{i.name}:{b.device_id}\n"
    return f"Successfully Face Export in below Device<br>{bio_success_msg}<br><br>Unsuccessfully Face Export in below Device<br>{bio_unsuccess_msg}<br> Please Check Error Log Doctype for more details" if bio_unsuccess_msg or bio_success_msg else ""

@frappe.whitelist()
def add_employee(empid,emp_name,date_of_joining,gender):
    
    filters = {
        "disabled":0
    }
    bio_success_msg = ""
    bio_unsuccess_msg = ""
    
    bio_mst = frappe.get_list("Biometric Master",fields=["name"],filters=filters,ignore_ifnull=True)
    for i in bio_mst:
        bio_doc = frappe.get_doc("Biometric Master",i.name)
        if bio_doc.biometric_name.lower() == "hikvision":
            _auto = json.loads(bio_doc.authorization)	
            if bio_doc.items:
                for b in bio_doc.items:     
                    # frappe.log_error(f"61: {bio_doc.url}:{type(bio_doc.url)}")       
                    url = bio_doc.url.replace("/ISAPI/AccessControl/AcsEvent?format=json","/ISAPI/AccessControl/UserInfo/Record?format=json") + "&devIndex=" + b.device_id
                    payload = json.dumps({"UserInfo" :                
                        {
                            "employeeNo": empid,
                            "name": emp_name,
                            "userType": "normal",
                            "closeDelayEnabled": False,
                            "Valid": {
                                "enable": True,
                                "beginTime": f"{date_of_joining}T00:00:00",
                                "endTime": "2033-12-11T23:59:59",
                                "timeType": "local"
                            },
                            "belongGroup": "",
                            "password": "",
                            "doorRight": "1",
                            "RightPlan": [{"doorNo": 1, "planTemplateNo": "1"}],
                            "maxOpenDoorTime": 0,
                            "openDoorTime": 0,
                            "localUIRight": False,
                            "gender": "female" if gender.lower() == "female" else "male",
                            "numOfCard": 0,
                            "numOfFP": 0,
                            "numOfFace": 1,
                            "PersonInfoExtends": [
                                {
                                    "value": ""
                                }
                            ]
                        }
                    })
                    auth = HTTPDigestAuth(_auto["username"],_auto["password"])    
                    statue_code,text = post_requests(url=url,auth=auth,data=payload)
                    # print("Line 92 ",statue_code)
                    # print("Line 93 ",text)
                    # frappe.log_error(f"94: {i.name}:{b.device_id}",text)
                    if statue_code != 200:
                        frappe.log_error(f"Error in New Employee add: {i.name}:{b.device_id}",text)
                        bio_unsuccess_msg += f"{i.name}:{b.device_id}\n"
                    else:
                        frappe.db.set_value("Employee",{"attendance_device_id":empid},"custom_employee_add_biometric",frappe.utils.frappe.utils.now_datetime())
                        bio_success_msg += f"{i.name}:{b.device_id}\n"
    return f"Successfully Employee Export in below Device<br>{bio_success_msg}<br><br>Unsuccessfully Employee Export in below Device<br>{bio_unsuccess_msg}<br> Please Check Error Log Doctype for more details" if bio_unsuccess_msg or bio_success_msg else ""    