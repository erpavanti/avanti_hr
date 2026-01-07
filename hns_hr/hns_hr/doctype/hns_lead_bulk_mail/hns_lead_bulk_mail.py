# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsLeadBulkMail(Document):	
	@frappe.whitelist()
	def lead_data(doc):
		lead_data = frappe.get_all("Lead", filters={
			"email_id" : ['is', "set"]
		}, fields=[
			"email_id",
			"lead_name"
		])
		
		if lead_data:
			return lead_data

	@frappe.whitelist()
	def send_mail(doc, selected_mails):
		if doc.hns_bulk_lead_details:
			recipients = []
			for row in doc.hns_bulk_lead_details:
				if not row.lead_name or not row.email_id:
					frappe.throw(f"<b>Row {row.idx} :</b> Full Name and Email Address Are Mandatory To Send Email")
				else:
					if selected_mails.get("hns_bulk_lead_details") and row.name in selected_mails.get("hns_bulk_lead_details"):
						recipients.append(row.email_id)
			if recipients:
				newsletter_doc = frappe.get_doc("Newsletter", doc.news_letter)
				newsletter_doc.send_newsletter(emails=recipients)
				newsletter_doc.email_sent = True
				newsletter_doc.email_sent_at = frappe.utils.now()
				newsletter_doc.total_recipients = len(recipients)
				newsletter_doc.save()
				return True