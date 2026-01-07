# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsPFMaster(Document):
	
	def before_validate(self):
     
	# 	# Company Validation
	# 	companies = []
	# 	for row in self.items:
	# 		if row.company in companies:
	# 			frappe.throw(f"Company '{row.company}' is already added. Please ensure each company is unique in the table.")
	# 		companies.append(row.company)

		# Effective Date Validation
		sql = f"""select a.effective_date 
            from `tabHns PF Master` as a
            where a.effective_date = '{self.effective_date}'
            and a.name !='{self.name}'
        """
		result = frappe.db.sql(sql,pluck=True)
		if result:
			frappe.throw(f"<b>Duplicate Tracking !!!!<br>Effective Date :'{self.effective_date}'</b>")