# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from itertools import groupby

class BiometricMaster(Document):
	pass
	# def before_save(self):
	# 	logs = frappe.get_all(
	# 			"Employee Checkin",
	# 			fields=[
	# 				"name",
	# 				"employee",
	# 				"log_type",
	# 				"time",
	# 				"shift",
	# 				"shift_start",
	# 				"shift_end",
	# 				"shift_actual_start",
	# 				"shift_actual_end",
	# 				"device_id",
	# 			],
	# 			filters={
	# 				"skip_auto_attendance": 0,
	# 				"attendance": ("is", "not set"),
	# 				"time": (">=", "2024-10-01"),					
	# 			},			
	# 			order_by="employee,time",			
	# 		)
	# 	if logs:
	# 		group_key = lambda x: (x["employee"],x["log_type"])  # noqa
	# 		for key, group in groupby(sorted(logs, key=group_key), key=group_key):
	# 			print("Line 35",key,type(key),list(group))

		
