# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

# import frappe
import frappe
import requests, base64
import json
from datetime import datetime,date
from requests.auth import HTTPBasicAuth
from frappe.model.document import Document
from PIL import Image
from frappe.utils.password import get_decrypted_password
from frappe.utils import getdate

class EmployeeAttendanceQRCode(Document):

	@frappe.whitelist()
	def grid_refresh(self):
		set_detail(self)

		return True

	@frappe.whitelist()
	def img_load(self):

		values = {"employee": self.employee}
		doc = frappe.db.sql("""
			select * from `tabEmployee`
			WHERE employee = %(employee)s
			""", values=values,as_dict=1)
			
		if doc:
			for e in doc:
				self.employee_image = e.image

	@frappe.whitelist()
	def save(self):

		# mTime = getdate()
		mDateTime = frappe.utils.now_datetime()

		mtime = mDateTime.strftime("%H:%M:%S")

		print("Line 44",mDateTime)
		print("Line 45",mtime)
		# print("Line 22",date.today())
		
		values = {"employee": self.employee}
		doc = frappe.db.sql("""
			select * from `tabEmployee`
			WHERE employee = %(employee)s
			""", values=values,as_dict=1)
		
		mcnt = frappe.db.count('Time Office Parameter')		
		mLogType = self.log_type
		if mcnt>0:
			doc_time_mst = frappe.db.sql(
				f"""
				select log_type from `tabTime Office Parameter` where '{mtime}' between from_time and to_time
				""",as_dict=1)			
			
			if doc_time_mst:
				for ei in doc_time_mst:
					mLogType = ei.log_type										
					self.log_type = mLogType				
			

		if doc:
			for e in doc:
				self.employee_image = e.image

		# 		self.append("details",{				
		# 			"employee": e.employee,
		# 			"employee_name": e.employee_name,
		# 			"log_type": mLogType,
		# 			"time":mDateTime,
		# 			"shift": e.default_shift
		# 			})
			
			
				# GridSrnoChange(self,"details")

				doc = frappe.new_doc("Employee Checkin")			
				doc.employee = e.employee
				doc.employee_name = e.employee_name
				doc.log_type = mLogType
				doc.shift = e.default_shift
				doc.time = mDateTime
				doc.save(ignore_permissions=True)
				self.employee = None							

				set_detail(self)

				return True

def GridSrnoChange(self,_GridTable):
	_tot = []				
	for i in self.get(_GridTable):					
		_tot.append(1)
	
	tot_row = sum(_tot)				

	for i in self.get(_GridTable):					
		if tot_row == 1:												
			i.idx = 1
		else:						
			i.idx = i.idx+1
		tot_row = tot_row -1

	grid_data = []
	for i in self.get(_GridTable):					
		grid_data.append(i)				

	self.set(_GridTable, [])
	
	_Row = 0
	for i in _tot:
		_Row += 1
		for ai in grid_data:				
			if _Row == ai.idx:
				self.append(_GridTable,ai)

	


def set_detail(self):

	to_remove = []
	for item in self.get("today_late"):
		to_remove.append(item)
	[self.remove(d) for d in to_remove]

	to_remove = []
	for item in self.get("in_office"):
		to_remove.append(item)
	[self.remove(d) for d in to_remove]

	to_remove = []
	for item in self.get("out_office"):
		to_remove.append(item)
	[self.remove(d) for d in to_remove]

	to_remove = []
	for item in self.get("present"):
		to_remove.append(item)
	[self.remove(d) for d in to_remove]

	to_remove = []
	for item in self.get("absent"):
		to_remove.append(item)
	[self.remove(d) for d in to_remove]								


	current_date = getdate()

	year = int(current_date.strftime('%Y'))
	month = int(current_date.strftime('%m'))
	day = int(current_date.strftime('%d'))
	# print("Line 43 ",year,month,day,type(year),type(month),type(day))

	start_time = datetime(year, month, day, 10, 15)
	# prev_time = datetime(year, month, day-1, 10, 0)
	# start_time = datetime(2023, 9, 13, 10, 15)
	# print("Line 38",prev_time)

	# yesterday_late= frappe.db.sql(
	# f"""
	# select c.employee,e.first_name,min(c.time) in_time
	# from `tabEmployee Checkin` c
	# inner join `tabEmployee` e on c.employee=e.name
	# where cast(c.time as date) = current_date()-1 and c.log_type='IN' and DATE_FORMAT(c.time, '%H:%i') >'10:15'
	# and c.employee not in 
	# (
	# select c.employee
	# from `tabEmployee Checkin` c
	# inner join `tabEmployee` e on c.employee=e.name
	# where cast(c.time as date) = current_date()-1 and c.log_type='IN' and DATE_FORMAT(c.time, '%H:%i') <='10:15'
	# group by c.employee
    # )
	# group by c.employee,e.first_name
	# order by c.time desc
	# """,as_dict=1)
	
	
	# # end_time = datetime(2023, 9, 14, 14, 45)

	# for i in yesterday_late:			
	# 	time_difference = i.in_time - (prev_time)
	# 	hours, remainder = divmod(time_difference.seconds, 3600)
	# 	minutes = remainder / 60
	# 	intime = i.in_time.strftime("%H:%M")
	# 	time_Diff = f"{intime}-{hours}:{round(minutes)}"
	# 	self.append("yesterday_late",
	# 		{
	# 			"employee_name":i.first_name,					
	# 			"in_time":time_Diff
	# 		})


	today_late= frappe.db.sql(
	f"""
	select a.first_name,a.in_time from
	(
	select c.employee,e.first_name,(c.time) in_time,c.log_type,ROW_NUMBER() OVER(partition by c.employee ORDER BY c.time ) AS id
	from `tabEmployee Checkin` c
	inner join `tabEmployee` e on c.employee=e.name 
	where cast(time as date) = current_date()	
	and c.log_type='IN'	
	) a
	where a.id=1
	and a.log_type='IN'
	order by a.in_time desc
	""",as_dict=1)		

	for i in today_late:

		mcnt = frappe.db.count('Time Office Parameter')
		if mcnt>0:
			mtime = i.in_time.strftime("%H:%M:%S")
			doc_time_mst = frappe.db.sql(
			f"""
			select log_type from `tabTime Office Parameter` where '{mtime}' between from_time and to_time
			and log_type='IN'
			""",as_dict=1)

			if not doc_time_mst:
				doc_time = frappe.db.sql(
					f"""					
					select log_type,to_time from `tabTime Office Parameter`  where to_time<'{mtime}' and log_type='IN'					
					""",as_dict=1)
				if doc_time:
					for t in doc_time:						
						delta_str = str(t.to_time)
						hours, minutes,sec = map(int, delta_str.split(':'))		
						start_time = datetime(year, month, day, hours, minutes)
				
				time_difference = i.in_time - (start_time)
				hours, remainder = divmod(time_difference.seconds, 3600)
			
				min = hours*60
				minutes = min + (remainder / 60)

				a1 = minutes - round(minutes)
				a2 = a1+1

				if a2>0.49:
					minutes = int(minutes - a2)

				intime = i.in_time.strftime("%H:%M")
				# time_Diff = f"{intime}-{hours}:{round(minutes)} Minit Late"			
				time_Diff = f"{intime} : {minutes} Minutes"
				self.append("today_late",
					{
						"employee_name":i.first_name,
						"in_time":time_Diff
					})

	# select log_type from `tabTime Office Parameter` where '{mtime}' between from_time and to_time
	in_office=frappe.db.sql(
	f"""
	select a.first_name,a.in_time from
	(
	select c.employee,e.first_name,(c.time) in_time,c.log_type,ROW_NUMBER() OVER(partition by c.employee ORDER BY c.time desc) AS id
	from `tabEmployee Checkin` c
	inner join `tabEmployee` e on c.employee=e.name 
	where cast(time as date) = current_date()		
	) a
	where a.id=1
	and a.log_type='IN'
	order by a.in_time desc
	""",as_dict=1)

	print("Line In Office ",in_office)		

	for i in in_office:				
		intime = i.in_time.strftime("%H:%M")

		

		in_time = f"{intime}"
		self.append("in_office",
			{
				"employee_name":i.first_name,
				"in_time":in_time
			})

	out_office=frappe.db.sql(
	f"""
	select a.first_name,a.in_time from
	(
	select c.employee,e.first_name,(c.time) in_time,c.log_type,ROW_NUMBER() OVER(partition by c.employee ORDER BY c.time desc) AS id
	from `tabEmployee Checkin` c
	inner join `tabEmployee` e on c.employee=e.name 
	where cast(time as date) = current_date()		
	) a
	where a.id=1
	and a.log_type='OUT'
	order by a.in_time desc
	""",as_dict=1)

	for i in out_office:
		outtime = i.in_time.strftime("%H:%M")
		out_time = f"{outtime}"
		self.append("out_office",
			{
				"employee_name":i.first_name,
				"out_time":out_time
			})

	print("Line Out Office ",out_office)	

	present= frappe.db.sql(
	"""
	select a.first_name,a.in_time from
	(
	select c.employee,e.first_name,(c.time) in_time,c.log_type,ROW_NUMBER() OVER(partition by c.employee ORDER BY c.time ) AS id
	from `tabEmployee Checkin` c
	inner join `tabEmployee` e on c.employee=e.name 
	where cast(time as date) = current_date()		
	) a
	where a.id=1	
	order by a.in_time desc
	""",as_dict=1)
	# print(present)

	# self.append("present",present)	
	for i in present:

		mcnt = frappe.db.count('Time Office Parameter')
		print("Line 304",mcnt)
		mode = ""

		if mcnt>0:
			mtime = i.in_time.strftime("%H:%M:%S")
			doc_time_mst = frappe.db.sql(
			f"""
			select log_type from `tabTime Office Parameter` where '{mtime}' between from_time and to_time
			and log_type='IN'
			""",as_dict=1)

			
			if not doc_time_mst:
				mode="LATE"
		
		present_time = i.in_time.strftime("%H:%M")		
		print("Line 281",present_time)
		self.append("present",
			{
				"employee_name":i.first_name,
				"time":present_time,
				"mode":mode
			})
	
	absent=frappe.db.sql(
	"""
	select first_name
	from `tabEmployee` 		
	where status='Active' and employee not in
	(
		select distinct employee from
		`tabEmployee Checkin`
		where status='Active' and cast(time as date) = current_date()
	)
	"""	,as_dict=1
	)

	for i in absent:
		self.append("absent",
			{
				"employee_name":i.first_name
			})


	detail=frappe.db.sql(
	"""
	select employee,employee_name,log_type,shift,time
	from `tabEmployee Checkin`
	where cast(time as date) = current_date()
	order by time desc
	"""	,as_dict=1
	)

	for i in detail:
		self.append("details",{				
			"employee": i.employee,
			"employee_name": i.employee_name,
			"log_type": i.log_type,
			"time":i.time,
			"shift": i.shift
			})

	return True	