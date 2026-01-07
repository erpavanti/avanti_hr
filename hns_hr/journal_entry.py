import frappe


def on_cancel(self,method):
    if self.custom_hns_manual_payroll_id :
        payroll = frappe.get_doc("Hns Manual Payroll",self.custom_hns_manual_payroll_id)
        if payroll.docstatus == 1 :
            frappe.throw(
                f"Cannot cancel because this document is linked with <b>{self.custom_hns_manual_payroll_id}</b>."
            )
