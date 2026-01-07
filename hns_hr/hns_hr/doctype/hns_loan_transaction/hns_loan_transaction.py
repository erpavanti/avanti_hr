# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsLoanTransaction(Document):

    def on_submit(self):
        if self.transaction_type == "Disbursement" and self.hns_loan_master and self.amount and self.date:
            self.add_disbursement()
        if self.transaction_type == "Recovery" and self.hns_loan_master and self.disbursement_plan:
            self.add_recovery()
    
    def add_recovery(self):
        parts = self.disbursement_plan.split("~")
        plan_date_str = parts[0].strip()
        plan_amount = float(parts[1].strip())
        date_parts = plan_date_str.split("-")
        plan_date = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"

        child_rows = frappe.get_all("Hns Disbursement Plan",
            filters={
                "parent": self.hns_loan_master,
                "date": plan_date,
                "amount": plan_amount
            },
            fields=["name", "recovery_amount"],
            order_by="idx asc",
            limit_page_length=1
        )

        if child_rows:
            selected_row = child_rows[0]
            existing_amount = selected_row.get("recovery_amount") or 0
            new_amount = existing_amount + self.amount

            frappe.db.set_value("Hns Disbursement Plan", selected_row["name"], "recovery_amount", new_amount)


    def add_disbursement(self):
        loan_doc = frappe.get_doc("Hns Loan Master", self.hns_loan_master)

        child_row = {
            "date": self.date,
            "amount": self.amount,
            "transaction_type": "Disbursement",
            "reference_doctype": self.doctype,
            "reference_docname": self.name
        }

        loan_doc.append("hns_loan_detail", child_row)
        loan_doc.flags.ignore_validate_update_after_submit = True
        loan_doc.flags.ignore_mandatory = True
        loan_doc.save(ignore_permissions=True)
 
    def on_cancel(self):
        if self.transaction_type == "Disbursement" and self.hns_loan_master:
            self.remove_disbursement_row()
        if self.transaction_type == "Recovery" and self.hns_loan_master and self.disbursement_plan:
            self.remove_recovery()
    
    def remove_recovery(self):
        parts = self.disbursement_plan.split("~")
        plan_date_str = parts[0]
        plan_amount = float(parts[1])

        date_parts = plan_date_str.split("-")
        plan_date = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
        
        child_rows = frappe.get_all("Hns Disbursement Plan",
            filters={
                "parent": self.hns_loan_master,
                "date": plan_date,
                "amount": plan_amount,
            },
            fields=["name"],
            order_by="idx asc",
            limit_page_length=1
        )

        if child_rows:
            selected_row_name = child_rows[0]["name"]
            child_doc = frappe.get_doc("Hns Disbursement Plan", selected_row_name)

            existing_amount = child_doc.recovery_amount or 0
            child_doc.recovery_amount = max(existing_amount - float(self.amount), 0)

            child_doc.flags.ignore_permissions = True
            child_doc.flags.ignore_mandatory = True
            child_doc.flags.ignore_validate_update_after_submit = True
            child_doc.save()

    def remove_disbursement_row(self):
        loan_doc = frappe.get_doc("Hns Loan Master", self.hns_loan_master)

        to_remove = None
        for row in loan_doc.hns_loan_detail:
            if row.date == self.date and row.amount == self.amount:
                to_remove = row
                break

        if to_remove:
            loan_doc.remove(to_remove)
            loan_doc.flags.ignore_validate_update_after_submit = True
            loan_doc.flags.ignore_mandatory = True
            loan_doc.save(ignore_permissions=True)

    

    