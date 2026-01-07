import frappe
import frappe.utils
import requests
import base64
import json
from datetime import datetime,date
from requests.auth import HTTPDigestAuth
from frappe.model.document import Document
from collections import defaultdict
from hrms.hr.doctype.shift_assignment.shift_assignment import (
	get_actual_start_end_datetime_of_shift,
)
from frappe.utils import get_datetime,getdate
from hns_hr.hns_hr.doctype.biometric_master import smartoffice,cosec, essl,smart_i

lead_dict = []
class Biometric_Punch_Data(Document):
	
	@frappe.whitelist()
	def Get_Data(self):
		if frappe.db.exists("Biometric_Punch_Data",{'name': self.name}):
			return False
	
		if not self.biometric_name:
			frappe.throw("Please Select Biometric Name !!!")
			return False

		if not self.punch_fr_date:
			frappe.throw("Please Select From Date !!!")
			return False

		if not self.punch_to_date:
			frappe.throw("Please Select To Date !!!")
			return False		
	
		if get_api_data(self):		
			return True

	@frappe.whitelist()
	def Update_Data(self):

		# to_remove = []

		for i in self.get("details"):
			if i.remark:
				if self.docstatus == 1:
					Grid_Load(self,i.attendance_device_id,i.time,i.log_type,False,"UPDATE")
				else:
					employee,employee_name,department,default_shift = frappe.db.get_value("Employee",{"attendance_device_id":i.attendance_device_id},["employee","employee_name","department","default_shift"])
					i.employee = employee
					i.employee_name = employee_name
					i.department = department
					i.shift = default_shift
	

		return True

	@frappe.whitelist()
	def Insert_Data(self):
		for i in self.get("details"):

			if not i.remark:
				filters = {"log_type": i.log_type,"employee": i.employee,"time": i.time}
				if not frappe.db.exists("Employee Checkin",filters):
				# if not ChkEmployee_CheckIn(i.log_type,i.employee,i.time):
			
					i.remark = ""
					doc = frappe.new_doc("Employee Checkin")			
					doc.employee= i.employee
					doc.employee_name= i.employee_name
					doc.log_type=i.log_type
					doc.shift= i.shift
					doc.time=i.time
					doc.skip_auto_attendance=0
					doc.device_id=""					
					doc.save(ignore_permissions=True) 
			
		return True

def get_api_data(self):
	bio_mst = frappe.get_doc("Biometric Master",self.biometric_name)
	self.url = bio_mst.url
	# print("Line 92 ",self.biometric_name.lower())
	if self.biometric_name.lower() == "smb":

		_fr_dat = datetime.strptime(self.punch_fr_date, "%Y-%m-%d")
		_to_dat = datetime.strptime(self.punch_to_date, "%Y-%m-%d")
		punch_fr_date = _fr_dat.strftime("%d%m%Y")+ "-" +_to_dat.strftime("%d%m%Y")

		a_url = self.url.replace("{0}",punch_fr_date)
		_auto = json.loads(bio_mst.authorization)	
		
		payload = ""

		usrPass = _auto["username"] + ":" + _auto["password"]		
		b64Val = base64.b64encode(usrPass.encode()).decode()
		response=requests.post(a_url,headers={"Authorization": "Basic %s" % b64Val},data=payload)
		r = json.loads(response.text)
	
		for i in r["attendance-daily"]:	
			
			Grid_Load(self,i["userid"],i["punch1"],"IN",True,"GET")
			Grid_Load(self,i["userid"],i["outpunch"],"OUT",True,"GET")			
			
		return True
	
	elif self.biometric_name.lower() == "hikvision":

		self._auto = json.loads(bio_mst.authorization)			

		self.from_date = self.punch_fr_date + "T00:00:00+05:30"
		self.to_date = self.punch_to_date + "T23:59:59+05:30"
		
		if bio_mst.items:
			final_dic = []
			lead_dict.clear()
			for b in bio_mst.items:
				self.url = self.url + "&devIndex=" + b.device_id
				r_json = post_requests(self.url,self._auto,self.from_date,self.to_date,0)				
				more_lead_forms(self.url,self._auto,self.from_date,self.to_date,r_json,0,b.log_type,b.device_id)

		# print("Line 140 ",lead_dict)
		final_dic = lead_dict
		# print("Line 141 ",final_dic)
		
		id_groups = defaultdict(list)
		for record in final_dic:
			record['time'] = datetime.strptime(record['time'], "%Y-%m-%d %H:%M:%S")
			id_groups[record['employeeNoString']].append(record)

		# Find the minimum and maximum time for each ID
		min_max_times = {}
		for id_, records in id_groups.items():
			min_time = min(records, key=lambda x: x['time'])['time']
			max_time = max(records, key=lambda x: x['time'])['time']
			min_max_times[id_] = {'min_time': min_time, 'max_time': max_time}

		# Print the results
		for id_, times in min_max_times.items():
			# print(f"ID: {id_}, Min Time: {times['min_time']}, Max Time: {times['max_time']}")
			min_time_str = times['min_time'].strftime("%d/%m/%Y %H:%M:%S")
			max_time_str = times['max_time'].strftime("%d/%m/%Y %H:%M:%S")
			Grid_Load(self,id_,min_time_str,"IN",True,"GET")
			Grid_Load(self,id_,max_time_str,"OUT",True,"GET")

		return True

def more_lead_forms(url,_auto,from_date,to_date,r,nextsearch,log_type,device_id,aId=None):
	# print("Line 172 ",r)
	if r:
		if r.get("AcsEvent").get("responseStatusStrg").lower() == "more":		
			nextsearch += 30		
			# print("Line 167 ",nextsearch)
			Lead_List_add(r,log_type,device_id,aId)		
			# print("Line 129",lead_dict)
			# print("Line 177 ",device_id)
			lead_forms = post_requests(url,_auto,from_date,to_date,nextsearch,aId)				
			return more_lead_forms(url,_auto,from_date,to_date,lead_forms,nextsearch,log_type,device_id,aId)
		else:		
			Lead_List_add(r,log_type,device_id,aId)		
			# print("Line 174")
			return lead_dict

def Lead_List_add(r,log_type,device_id,aId=None):		
	# print("Line 186 ",device_id)		
	return lead_string(r,log_type,device_id,aId)

def lead_string(r,log_type,device_id,aId=None):
	# print("Line 189 ",r["AcsEvent"]["totalMatches"])
	a_dic = []
	
	if r["AcsEvent"]["totalMatches"]>0:		
		for i in r["AcsEvent"]["InfoList"]:
			if i.get("employeeNoString"):
				# pass
				time = i.get("time")
				punch_date = time.replace("T"," ")[0:-6]
			
				atten_add(i.get("employeeNoString"),punch_date,log_type,device_id)
				if not aId:
					frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=device_id),"last_sync_of_checkin",punch_date)
	return a_dic

def GetEmployee_Detail(_attendance_device_id):
	values = {'attendance_device_id': _attendance_device_id}	
	doc = frappe.db.sql("""
	select employee,employee_name,department,default_shift from `tabEmployee`
	WHERE attendance_device_id = %(attendance_device_id)s
	""", values=values,as_dict=1)
	return doc


def Grid_Load(self,_attendance_device_id,_Time,_LogType,_ChgDateFormate,_Mode):
	_Flag = True
	if _Mode == "GET":
		if frappe.db.exists("Biometric_Punch_Data_Item",{"log_type": _LogType,"attendance_device_id": _attendance_device_id,"time": _Time}):
			_Flag = False
	
	if _Mode == "UPDATE":
		# print("Line No 226 :",self.docstatus)
		filters = {"log_type": _LogType,"attendance_device_id": _attendance_device_id,"time": _Time,"parent":self.name}
		if frappe.db.exists("Biometric_Punch_Data_Item",filters):
			bdoc = frappe.db.get_value("Biometric_Punch_Data_Item",filters,"name")
			# print("Line No 220 : ",bdoc)
			frappe.db.get_value("Biometric_Punch_Data_Item",filters,"name")
			employee,employee_name,department,default_shift = frappe.db.get_value("Employee",{"attendance_device_id":_attendance_device_id},["employee","employee_name","department","default_shift"])
			frappe.db.set_value("Biometric_Punch_Data_Item",bdoc,"employee",employee,update_modified=False)
			frappe.db.set_value("Biometric_Punch_Data_Item",bdoc,"employee_name",employee_name,update_modified=False)
			frappe.db.set_value("Biometric_Punch_Data_Item",bdoc,"department",department,update_modified=False)
			frappe.db.set_value("Biometric_Punch_Data_Item",bdoc,"shift",default_shift,update_modified=False)
		
	if _Flag:
		if _Time:
			# print("B : ",_Time)
			doc = GetEmployee_Detail(_attendance_device_id)
			# print("Line no 224 : ",doc)
			if _ChgDateFormate:				
				_datetime = datetime.strptime(_Time, "%d/%m/%Y %H:%M:%S")
			else:
				_datetime = _Time

			remark_employee = ""

			if doc:
				for e in doc:
					# print("Line no 282: ",e.employee)
					default_shift = ""
					if not e.default_shift:
						remark_employee += "Shift Blank"
					else:
						default_shift = e.default_shift

					if e.default_shift in ["Dynamic","dynamic"]:
						default_shift = e.default_shift
					
					self.append("details",{
						"attendance_device_id":_attendance_device_id,
						"time":_datetime,
						"log_type":_LogType,
						"employee": e.employee,
						"employee_name": e.employee_name,
						"department": e.department,
						"shift": default_shift,
						"remark":remark_employee
						})
					# print("Line no 248 : ",self.details)
				
			else:
				self.append("details",{
					"attendance_device_id":_attendance_device_id,
					"time": _datetime,
					"log_type":_LogType,
					"employee": "",
					"employee_name": "",
					"department": "",
					"shift": "",	
					"remark":"Employee Not Link With Employee Master"
					})

@frappe.whitelist()
def add_log_based_on_employee_field(
	naming_series,
	biometric_name,
	employee_field_value,
	log_type,
	time,
	mode,
	remark,
	lattitude=0,
	longitude=0,		
	image_name="",
	encoded_file_data="",	
	employee_fieldname="name",
):
	"""Finds the relevant Employee using the employee field value and creates a Employee Checkin.

	:param employee_field_value: The value to look for in employee field.
	:param timestamp: The timestamp of the Log. Currently expected in the following format as string: '2019-05-08 10:48:08.000000'
	:param device_id: (optional)Location / Device ID. A short string is expected.
	:param log_type: (optional)Direction of the Punch if available (IN/OUT).
	:param skip_auto_attendance: (optional)Skip auto attendance field will be set for this log(0/1).
	:param employee_fieldname: (Default: attendance_device_id)Name of the field in Employee DocType based on which employee lookup will happen.
	"""
	
	if not employee_field_value or not time:
		frappe.throw(("'Employee_field_value' and 'time stamp' are required."))


	if image_name:
		decoded_data = base64.b64decode(encoded_file_data)		
		file_data = frappe.utils.file_manager.save_file(image_name, decoded_data,"Biometric_Punch_Data_Item","vvv", "Home")


	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee_field_value},
		["name", "employee_name", "default_shift", "department", "attendance_device_id"],
		as_dict=True,
	)
	
	if employee:
		employee = employee[0]
	else:
		frappe.throw(
			("No Employee found for the given employee field value. '{}': {}").format(
				employee_fieldname, employee_field_value
			)
		)
		
	if image_name:
		_file_url = file_data.file_url
	else:
		_file_url = None

	doc = frappe.new_doc("Biometric_Punch_Data")
	doc.naming_series = naming_series
	doc.biometric_name = biometric_name
	doc.punch_fr_date = date.today()
	doc.punch_to_date = date.today()	
		
	doc.append("details",{
			"attendance_device_id":employee["attendance_device_id"],
			"employee":employee["name"],
			"employee_name":employee["employee_name"],
			"department":employee["department"],
			"log_type":log_type,
			"time":time,
			"mode":mode,
			"remark":remark,			
			"image_url" : _file_url,
			"lattitude":lattitude,
			"longitude":longitude,
			"shift":employee["default_shift"]
		})
	doc.insert()

	if image_name:
		if file_data.name:			
			
			img_url = frappe.db.get_values(
				"File",
				{"file_url": file_data.file_url},
				["name"],
				as_dict=True,
			)			
			if img_url:
				img_url = img_url[0]							
				file_doc = frappe.get_doc("File", img_url.name)
				file_doc.file_name = image_name
				file_doc.attached_to_name = doc.name
				file_doc.save()				

	return doc	


def post_requests(url,_auto,from_date,to_date,nextsearch,aId=None):
	
	auth = HTTPDigestAuth(_auto["username"],_auto["password"])

	payload = {"AcsEventCond":
		{
			"searchID":"0",
			"searchResultPosition":nextsearch,
			"maxResults":30,
			"major":0,
			"minor":0,						
			"startTime":from_date,
			"endTime":to_date
		}
	}
	# print("Line no 428 : ", payload)
	# print("Line no 429 : ", type(payload))
	if aId:
		payload['AcsEventCond']['employeeNoString'] = aId
	# print("Line no 432 : ", payload)
	payload = json.dumps(payload)
	# print("Line no 434 : ", payload)
	# "employeeNoString":"500080",
	print("Line 416 ",url,"-",auth,"-",payload)
	response = requests.post(url,auth = auth,headers={},data=payload,verify=False)
	# print("Line 438 ",response.status_code)
	if response.status_code == 200:
		# print("Line 440 ",response.json())
		return frappe._dict(response.json())
	else:
		return {}

@frappe.whitelist()
def auto_biometric_data_post(of_fr_date=None,of_to_date=None,employee=None,doc_name=None):
	aId = ""
	filters = {
		"disabled":0
	}
	if doc_name:
		filters["name"] = doc_name
     
	if employee:
		aId = frappe.db.get_value("Employee", employee, "attendance_device_id")
	bio_mst = frappe.get_list("Biometric Master",fields=["name"],filters=filters,ignore_ifnull=True)
	# print("Line 441",bio_mst)
	msg = ""
	for i in bio_mst:
		bio_doc = frappe.get_doc("Biometric Master",i.name)
		url = bio_doc.url
		# _fr_dat = bio_doc.last_sync_of_checkin
		_to_dat = frappe.utils.now_datetime()

		if bio_doc.biometric_name.lower() == "hikvision":
			_auto = json.loads(bio_doc.authorization)

			_tdat = _to_dat.strftime("%Y-%m-%d")
			_ttime = _to_dat.strftime("%H:%M:%S")
			to_date = f"{_tdat}T{_ttime}+05:30"

			if bio_doc.items:
				for b in bio_doc.items:
					url = bio_doc.url + "&devIndex=" + b.device_id

					from_date = get_fr_date(b.last_sync_of_checkin)

					if of_fr_date and of_to_date:
						
						of_fr_date = get_datetime(of_fr_date)
						of_to_date = get_datetime(of_to_date)

						_fdat = of_fr_date.strftime("%Y-%m-%d")
						_ftime =  of_fr_date.strftime("%H:%M:%S")
						from_date = f"{_fdat}T{_ftime}+05:30"

						_tdat = of_to_date.strftime("%Y-%m-%d")
						_ttime =  of_to_date.strftime("%H:%M:%S")
						to_date = f"{_tdat}T{_ttime}+05:30"					
						

					r_json = post_requests(url,_auto,from_date,to_date,0,aId)
					print("Line 494",url,from_date,to_date,aId)
					if r_json:
						if r_json.get("AcsEvent").get("responseStatusStrg").lower() == "no match":							
							# frappe.msgprint("Data Not Found")
							msg += f"Unable to find data for device ID {b.device_id}\n"
						else:
							more_lead_forms(url,_auto,from_date,to_date,r_json,0,b.log_type,b.device_id,aId)

		elif bio_doc.biometric_name.lower() == "smartoffice":
			if bio_doc.items:
				for b in bio_doc.items:
					url = bio_doc.url
					from_date = (b.last_sync_of_checkin or _to_dat).strftime("%Y-%m-%d")
					to_date = _to_dat.strftime("%Y-%m-%d")

					if of_fr_date and of_to_date:
						from_date = getdate(of_fr_date).strftime("%Y-%m-%d")
						to_date = getdate(of_to_date).strftime("%Y-%m-%d")

					
					r_json = smartoffice.post_requests(url,from_date,to_date)

					if r_json:
						mlast_sync_date = None
						for i in r_json:								
							mlast_sync_date = i.get("LogDate")
							atten_add(i.get("EmployeeCode"),mlast_sync_date,b.log_type,b.device_id)
						if mlast_sync_date and b.device_id:
							frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=b.device_id),"last_sync_of_checkin",mlast_sync_date)
					else:
						# frappe.throw("Data Not Found")
						msg += f"Unable to find data for device ID {b.device_id}\n"

		elif bio_doc.biometric_name.lower() == "essl":
			if bio_doc.items:
				_auto = json.loads(bio_doc.authorization)
				for b in bio_doc.items:
					url = bio_doc.url
					from_date = (b.last_sync_of_checkin or _to_dat).strftime("%Y-%m-%d")
					to_date = _to_dat.strftime("%Y-%m-%d")

					if of_fr_date and of_to_date:
						from_date = getdate(of_fr_date).strftime("%Y-%m-%d")
						to_date = getdate(of_to_date).strftime("%Y-%m-%d")

					
					r_json = essl.post_requests(url,from_date,to_date,b.device_id,_auto,aId)

					if r_json.get("status") == 0:
						# frappe.throw("Data Not Found")
						msg += f"Unable to find data for device ID {b.device_id}\n"
					elif r_json and r_json.get("dataJson") and r_json.get("status") == 1:
						mlast_sync_date = None
						for i in r_json.get("dataJson"):
							mlast_sync_date = i.get("date")
							atten_add(i.get("EmpCode"),mlast_sync_date,b.log_type,b.device_id)
						if mlast_sync_date and b.device_id:
							frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=b.device_id),"last_sync_of_checkin",mlast_sync_date)              
       
		elif bio_doc.biometric_name.lower() == "cosec":
			if bio_doc.items:
				_auto = json.loads(bio_doc.authorization)
				for b in bio_doc.items:
					url = bio_doc.url
					from_date = (b.last_sync_of_checkin or _to_dat).strftime("%d%m%Y")
					to_date = _to_dat.strftime("%d%m%Y")

					if of_fr_date and of_to_date:
						from_date = getdate(of_fr_date).strftime("%d%m%Y")
						to_date = getdate(of_to_date).strftime("%d%m%Y")

					
					r_json = cosec.post_requests(url,from_date,to_date,_auto,aId)
					# frappe.log_error("509",r_json)
					if not r_json or not r_json.get("event-acs-date"):
						# frappe.throw("Data Not Found")
						msg += f"Unable to find data for device ID {b.device_id}\n"
						frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=b.device_id),"last_sync_of_checkin",of_to_date)
					elif r_json and r_json.get("event-acs-date"):
						mlast_sync_date = None
						for i in r_json.get("event-acs-date"):									
							mlast_sync_date = datetime.strptime(i.get("eventdatetime"), '%d/%m/%Y %H:%M:%S')
							atten_add(i.get("userid"),mlast_sync_date,b.log_type,b.device_id)
						if mlast_sync_date and b.device_id:
							frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=b.device_id),"last_sync_of_checkin",mlast_sync_date)
         
		elif bio_doc.biometric_name.lower() == "smart i":
			if bio_doc.items:
				_auto = json.loads(bio_doc.authorization)
				for b in bio_doc.items:
					# print("526",of_fr_date,of_to_date)
					url = bio_doc.url
					from_date = (b.last_sync_of_checkin or _to_dat).strftime("%Y-%m-%d %H:%M:%S")
					to_date = _to_dat.strftime("%Y-%m-%d %H:%M:%S")


					if of_fr_date and of_to_date:
						from_date = of_fr_date
						to_date = of_to_date

					r_json = smart_i.post_requests(url,from_date,to_date,_auto,aId)					
					if isinstance(r_json,str):
						r_json = json.loads(r_json)

					if not r_json or not r_json.get("Result"):
						msg += f"Unable to find data for device ID {b.device_id}\n"
						frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=b.device_id),"last_sync_of_checkin",of_to_date)
					elif r_json and r_json.get("Result"):
						mlast_sync_date = None
						for i in r_json.get("Result").get("transactionObjects"):									
							mlast_sync_date = f"{i.get('TransactionDate')} {i.get('TransactionTime').replace(' ','')}"
							mlast_sync_date = datetime.strptime(mlast_sync_date, '%d/%m/%Y %H:%M:%S')							
							atten_add(i.get("EmployeeCode"),mlast_sync_date,b.log_type,b.device_id)
						if mlast_sync_date and b.device_id:
							frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=b.device_id),"last_sync_of_checkin",mlast_sync_date)         
					
	if msg:
		frappe.msgprint(msg)
	return True
		
def atten_add(_attendance_device_id,_Time,log_type,device_id):
	if _attendance_device_id and _Time:
		if frappe.db.exists("Employee",{"attendance_device_id":_attendance_device_id,"status":"Active"}):

			employee,employee_name,default_shift = frappe.db.get_value("Employee",{"attendance_device_id":_attendance_device_id},["employee","employee_name","default_shift"])
			# print("530",employee,_Time)
			if not frappe.db.exists("Employee Checkin",{"employee": employee,"time": _Time}):
				# print("532",employee)
				if employee:
					# print("Line 480 ", log_type)
					emp_log_type = "" if log_type == "OddEven-InOut" else log_type
					if log_type == "OddEven-InOut" and default_shift:
						emp_log_type = get_odd_even(employee,_Time)
					# print("Line 483 ", employee,_Time,log_type)
					att_doc = frappe.new_doc("Employee Checkin")
					att_doc.employee = employee
					att_doc.employee_name = employee_name
					att_doc.time = _Time
					# att_doc.shift = default_shift
					att_doc.log_type = emp_log_type if emp_log_type else ""
					att_doc.device_id = device_id
					if device_id:
						device_name = frappe.db.get_value("Biometric Master Item",{'device_id': device_id},['device_name'])
						if device_name:
							att_doc.custom_biometric_device_name = device_name
					# print("Line 495 ", employee,_Time,log_type)
					if not emp_chk_in_time_second(att_doc):
						att_doc.save()
					# print("Line 498 ", att_doc.name)

def get_odd_even(employee,time):
	shift_actual_timings = get_actual_start_end_datetime_of_shift(
			employee, get_datetime(time), True
		)
	if shift_actual_timings:
		f_date = shift_actual_timings.actual_start
		t_date = shift_actual_timings.actual_end
	else:
		today_dat = frappe.utils.now_datetime() #frappe.utils.add_days(frappe.utils.now_datetime(),-1)
		_dat = today_dat.strftime("%Y-%m-%d")	
		f_date = f"{_dat} 00:00:00"
		t_date = f"{_dat} 23:59:59"
	num = frappe.db.count("Employee Checkin",{"employee": employee,"time": ["between",(f_date,t_date)]})
	if (num % 2) == 0:
		return "IN"
	else:
		return "OUT"

def get_fr_date(dat):
	if dat:
		_fdat = dat.strftime("%Y-%m-%d")
		_ftime = "00:00:00"
		from_date = f"{_fdat}T{_ftime}+05:30"
	else:
		from_date = "2024-05-17T00:00:00+05:30"
	return from_date


def emp_chk_in_time_second(doc):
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
		return True
	return False