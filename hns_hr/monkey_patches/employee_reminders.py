import frappe
from frappe import _
from hrms.controllers import employee_reminders
import frappe.utils
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

reminder_temp = read_parameter("Employee","Birthday_Email_Temp")

def send_custom_birthday_reminder(recipients, reminder_text, birthday_persons, message, sender=None):
    if not reminder_temp:
        frappe.sendmail(
            sender=sender,
            recipients=recipients,
            subject=_("Birthday Reminder"),
            template="birthday_reminder",
            args=dict(
                reminder_text=reminder_text,
                birthday_persons=birthday_persons,
                message=message,
            ),
            header=_("Birthday Reminder 🎂"),
        )
    elif reminder_temp and frappe.db.exists("Email Template", reminder_temp):
        email_template = frappe.get_doc("Email Template", reminder_temp)
        for employee in birthday_persons:
            employee_doc = frappe.get_doc("Employee",{
                'employee_name' : employee.get("name"),
                'personal_email' : employee.get("personal_email"),
                'status' : 'Active'
            })
            context = employee_doc.as_dict()
            subject = frappe.render_template(email_template.subject, context)
            if not email_template.use_html:
                message = frappe.render_template(email_template.response, context)
            else:
                message = frappe.render_template(email_template.response_html, context)

            frappe.sendmail(
                sender=sender,
                recipients=recipients,
                header=_("Birthday Reminder 🎂"),
                doctype="Employee",
                subject=subject,
                message=message,
            )

employee_reminders.send_birthday_reminder = send_custom_birthday_reminder