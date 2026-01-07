# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt


import frappe
from frappe.model.document import Document
from frappe.utils import add_months, getdate, formatdate
from datetime import date


class HnsLoanMaster(Document):
    pass 
    def on_submit(self):
        amt_gap = (self.full_loan_amount / self.disbursement_installment)
        total_entry = int(amt_gap)
        start_date = self.disbursement_start_dt

        if frappe.db.exists("Hns Disbursement Plan",{"reference_doctype":self.name}):
            frappe.msgprint(("Disbursement Plan Already Exists For This Loan Master"), alert=True)
        else:
            for i in range(total_entry):
                # print("line 22",i+1)
                doc = frappe.new_doc("Hns Disbursement Plan")
                doc.naming_series = "DP.-.{employee}.-.#####"
                doc.status = "Active"
                doc.frequency = "Monthly"
                doc.amount_disbursed = self.disbursement_installment
                doc.plan_date = add_months(start_date, i)
                doc.employee = self.employee
                doc.employee_name = self.employee_name
                doc.reference_doctype = self.name
                # doc.hns_site_location = self.hns_site_location
                
                doc.insert(ignore_permissions=True,ignore_mandatory=True)
                doc.save()

            frappe.msgprint(("Created Disbursement Plan"))
        
        recovery_amt_gap = (self.full_loan_amount / self.recovery_installment)
        total_entry = int(recovery_amt_gap)
        start_date = getdate(self.recovery_start_dt)
        generated_amount = 0
        print("generated_amount1",generated_amount)
        
        if frappe.db.exists("Hns Recovery Plan",{"reference_doctype":self.name}):
            frappe.msgprint(('Recovery Plan Already Exists For This Loan Master'))
        
        else:
            if self.recovery_frequency == "Monthly":
                for i in range(total_entry): 
                    doc = frappe.new_doc("Hns Recovery Plan")
                    doc.naming_series = "RP.-.{employee}.-.#####"
                    doc.status = "Active"
                    doc.frequency = self.recovery_frequency
                    doc.installment_amount = self.recovery_installment
                    doc.date = add_months(start_date, i)
                    doc.employee = self.employee
                    doc.employee_name = self.employee_name
                    doc.reference_doctype = self.name
                    # doc.hns_site_location = self.hns_site_location
                    generated_amount += self.recovery_installment
                    print("generated_amount2",generated_amount)
                    
                    doc.installment_amount = self.set_installment_amount(i, total_entry, generated_amount)
                    
                    doc.insert(ignore_permissions=True,ignore_mandatory=True)
                    doc.save()
                    
                    
            elif self.recovery_frequency == "Quarterly":
                for i in range(total_entry): 
                    doc = frappe.new_doc("Hns Recovery Plan")
                    doc.naming_series = "RP.-.{employee}.-.#####"
                    doc.status = "Active"
                    doc.frequency = self.recovery_frequency
                    doc.installment_amount = self.recovery_installment
                    doc.date = add_months(start_date, i * 3)
                    doc.employee = self.employee
                    doc.employee_name = self.employee_name
                    doc.reference_doctype = self.name
                    
                    generated_amount += self.recovery_installment
                    print("generated_amount2",generated_amount)
                    
                    doc.installment_amount = self.set_installment_amount(i, total_entry, generated_amount)
                    
                    doc.insert(ignore_permissions=True,ignore_mandatory=True)
                    doc.save()
                    
            else:
                doc = frappe.new_doc("Hns Recovery Plan")
                doc.naming_series = "RP.-.{employee}.-.#####"
                doc.status = "Active"
                doc.frequency = self.recovery_frequency
                doc.installment_amount = self.recovery_installment
                doc.date = start_date
                doc.employee = self.employee
                doc.employee_name = self.employee_name
                doc.reference_doctype = self.name
                # doc.hns_site_location = self.hns_site_location
                
                doc.insert(ignore_permissions=True,ignore_mandatory=True)
                doc.save()
        
            frappe.msgprint(('Created Recovery Plan'))
        
    def validate(self):
        if self.disbursement_start_dt and self.disbursement_start_dt < self.apply_date:
            frappe.throw("Disbursement Start Date cannot be before Apply Date")

        if self.recovery_start_dt and self.recovery_start_dt < self.apply_date:
            frappe.throw("Recovery Start Date cannot be before Apply Date")

    # @frappe.whitelist()
    # def generate_disbursement(self):
    #     amt_gap = (self.full_loan_amount / self.disbursement_installment)
    #     total_entry = int(amt_gap)
    #     start_date = self.disbursement_start_dt

    #     if frappe.db.exists("Hns Disbursement Plan",{"reference_doctype":self.name}):
    #         return "false"
    #     else:
    #         for i in range(total_entry): 
    #             # print("line 22",i+1)
    #             doc = frappe.new_doc("Hns Disbursement Plan")
    #             doc.naming_series = "DP.-.{employee}.-.#####"
    #             doc.status = "Active"
    #             doc.frequency = "Monthly"
    #             doc.amount_disbursed = self.disbursement_installment
    #             doc.plan_date = add_months(start_date, i)
    #             doc.employee = self.employee
    #             doc.employee_name = self.employee_name
    #             doc.reference_doctype = self.name
    #             # doc.hns_site_location = self.hns_site_location
                
    #             doc.insert(ignore_permissions=True,ignore_mandatory=True)
    #             doc.save()

    #         return "true"


    # @frappe.whitelist()
    # def generate_recovery_plan(self):
        # recovery_amt_gap = (self.full_loan_amount / self.recovery_installment)
        # total_entry = int(recovery_amt_gap)
        # start_date = getdate(self.recovery_start_dt)
        
        # if frappe.db.exists("Hns Recovery Plan",{"reference_doctype":self.name}):
        #     return "false"
        
        # else:
        #     if self.recovery_frequency == "Monthly":
        #         for i in range(total_entry): 
        #             doc = frappe.new_doc("Hns Recovery Plan")
        #             doc.naming_series = "RP.-.{employee}.-.#####"
        #             doc.status = "Active"
        #             doc.frequency = self.recovery_frequency
        #             doc.installment_amount = self.recovery_installment
        #             doc.date = add_months(start_date, i)
        #             doc.employee = self.employee
        #             doc.employee_name = self.employee_name
        #             doc.reference_doctype = self.name
        #             # doc.hns_site_location = self.hns_site_location
                    
        #             doc.insert(ignore_permissions=True,ignore_mandatory=True)
        #             doc.save()
                    
        #     elif self.recovery_frequency == "Quarterly":
        #         for i in range(total_entry): 
        #             doc = frappe.new_doc("Hns Recovery Plan")
        #             doc.naming_series = "RP.-.{employee}.-.#####"
        #             doc.status = "Active"
        #             doc.frequency = self.recovery_frequency
        #             doc.installment_amount = self.recovery_installment
        #             doc.date = add_months(start_date, i * 3)
        #             doc.employee = self.employee
        #             doc.employee_name = self.employee_name
        #             doc.reference_doctype = self.name
        #             # doc.hns_site_location = self.hns_site_location
                    
        #             doc.insert(ignore_permissions=True,ignore_mandatory=True)
        #             doc.save()
                    
        #     else:
        #         doc = frappe.new_doc("Hns Recovery Plan")
        #         doc.naming_series = "RP.-.{employee}.-.#####"
        #         doc.status = "Active"
        #         doc.frequency = self.recovery_frequency
        #         doc.installment_amount = self.recovery_installment
        #         doc.date = start_date
        #         doc.employee = self.employee
        #         doc.employee_name = self.employee_name
        #         doc.reference_doctype = self.name
        #         # doc.hns_site_location = self.hns_site_location
                
        #         doc.insert(ignore_permissions=True,ignore_mandatory=True)
        #         doc.save()

        #     return "true"
        
    @frappe.whitelist()
    def generate_disbursement_recovery_payment_details(self):
        dis_query = f"""
            select name as id,actual_date AS date,actual_amt AS amount,'Disbursement' AS type
            from `tabHns Disbursement Plan`
            where accounts_payment_link != '' and reference_doctype = '{self.name}'
        """
        dis = frappe.db.sql(dis_query, as_dict=1)

        rec_query = f"""
            select name as id,ded_date AS date,ded_amt AS amount,'Recovery' AS type
            from `tabHns Recovery Plan`
            where payment_link != '' and reference_doctype = '{self.name}'
        """
        rec = frappe.db.sql(rec_query, as_dict=1)
        
        res = dis + rec

        return res

    @frappe.whitelist()
    def hide_generate_button(self):
        hns_disbursement_plan =  frappe.db.exists("Hns Disbursement Plan",{"reference_doctype":self.name})
        hns_recovery_plan =  frappe.db.exists("Hns Recovery Plan",{"reference_doctype":self.name})
        
        return {
            "disbursement": True if hns_disbursement_plan else False,
            "recovery": True if hns_recovery_plan else False
        }
        
    @frappe.whitelist()
    def set_installment_amount(self, i, total_entry, generated_amount):
        remaining_amt = self.full_loan_amount - generated_amount
        # print("remaining_amt", remaining_amt)

        if i == total_entry - 1 and remaining_amt > 0:
            return self.recovery_installment + remaining_amt
        else:
            return self.recovery_installment