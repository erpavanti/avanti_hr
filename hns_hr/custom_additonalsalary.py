# Import the required modules
import frappe
from frappe import _, bold
from frappe.model.document import Document
from frappe import get_list
from frappe.utils.data import getdate
from frappe.utils import comma_and, formatdate

def before_save(self,method):
    filters = {
			"employee":self.employee,
			"company":self.company,
            "docstatus":1
    }
    fields = ['name','payroll_date','is_recurring','from_date','to_date','salary_component']
    doc = get_list("Additional Salary", filters=filters, fields=fields)
    for i in doc:
        payroll_date = getdate(i.payroll_date)
        month = payroll_date.strftime('%m')
        year = payroll_date.strftime('%y')
        date = getdate(self.payroll_date)
        datemonth = date.strftime('%m')
        dateyear = date.strftime('%y')
        salarycomponet = i.salary_component
        salarycomponet2 = self.salary_component
        is_recurring = i.is_recurring
        
        if(year == dateyear and month == datemonth and salarycomponet == salarycomponet2 and is_recurring == 0):
            frappe.throw(
                _(
                    "Additional Salary: {0} already exist for Salary Component: {1} for Date {2}"
                ).format(
                    bold(comma_and(i.name)),
                    bold(self.salary_component),
                    bold(formatdate(self.payroll_date))
                )
            )
        
        elif(self.is_recurring == 1 and is_recurring == 1):
            fpayroll_date1 = getdate(i.from_date)
            fmonth1 = fpayroll_date1.strftime('%m')
            fyear1 = fpayroll_date1.strftime('%y')

            fpayroll_date2 = getdate(self.to_date)
            fmonth2 = fpayroll_date2.strftime('%m')
            fyear2 = fpayroll_date2.strftime('%y')

            from_date = getdate(self.from_date)
            month1 = from_date.strftime('%m')
            year1 = from_date.strftime('%y')

            to_date = getdate(self.to_date)
            month2 = to_date.strftime('%m')
            year2 = to_date.strftime('%y')

            if(salarycomponet == salarycomponet2 and fmonth1 == month1 and fyear1 == year1 and fmonth2 == month2 and fyear2 == year2):
                frappe.throw(
                    _(
                        "Additional Salary: {0} already exist for Salary Component: {1} for period {2} and {3}"
                    ).format(
                        bold(comma_and(i.name)),
                        bold(self.salary_component),
                        bold(formatdate(self.from_date)),
                        bold(formatdate(self.to_date)),
                    )
                )

        
@frappe.whitelist()
def create_recovery_plan(employee, employee_name, payroll_date, diff_amt ,docname,last_reference_doctype,ref_recovery_doc):
    recovery_plan = frappe.get_doc({
        "doctype": "Hns Recovery Plan",
        "employee": employee,
        "employee_name": employee_name,
        "date": payroll_date,
        "frequency": "Single",
        "status": "Active",
        "installment_amount": diff_amt,
        "reference_doctype" :last_reference_doctype,
        "ref_recovery_id":ref_recovery_doc,
        # "payment_doctype": "Additional Salary",
        # "ded_date": payroll_date,
        # "payment_link": docname,
        # "ded_amt": diff_amt
    })

    recovery_plan.insert()
    frappe.db.commit()

    return recovery_plan.name

       
