# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsProfessionalTax(Document):
    pass
	# def before_validate(self):
	# 	companies = []
	# 	for row in self.items:
	# 		if row.company in companies:
	# 			frappe.throw(f"Company '{row.company}' is already added. Please ensure each company is unique in the table.")
	# 		companies.append(row.company)
