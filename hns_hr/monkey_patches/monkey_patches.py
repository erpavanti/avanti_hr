def apply_monkey_patches():
    
    # employee_reminders
    from hrms.controllers import employee_reminders
    from hns_hr.monkey_patches.employee_reminders import send_custom_birthday_reminder
    employee_reminders.send_birthday_reminder = send_custom_birthday_reminder


    # payroll_entry
    from hrms.payroll.doctype.payroll_entry import payroll_entry
    from hns_hr.monkey_patches.payroll_entry import get_filtered_employees
    payroll_entry.get_filtered_employees = get_filtered_employees