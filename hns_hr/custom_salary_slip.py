import frappe
from frappe.utils import flt,cint,getdate,date_diff,cstr
from hns_hr.custom_payroll_entry import Get_Checkin_Summary
from hrms.hr.utils import  get_holiday_dates_for_employee
from erpnext.setup.doctype.employee.employee import (
	get_holiday_list_for_employee,
)


def before_validate(self,method):
    if self.payroll_entry:
        doc = frappe.get_doc("Payroll Entry",self.payroll_entry)
        for i in doc.employees:
            if i.employee == self.employee:
                self.custom_working_hours = i.custom_working_hours
                self.custom_incentive_hours = i.custom_overtime_hours
                self.custom_shift_hours = i.custom_shift_hours
                self.custom_monthly_shift_hours = i.custom_monthly_shift_hours
                
                set_late_early_min(self)
                break
                    
    elif not self.payroll_entry:
        checkin_data = Get_Checkin_Summary(
            self.employee, self.start_date, self.end_date
        )
        if checkin_data and checkin_data[0]:
            self.custom_working_hours = checkin_data[0].total_present_hours
            self.custom_incentive_hours = checkin_data[0].total_approved_overtime_hours
            self.custom_shift_hours = checkin_data[0].total_shift_hours
            self.custom_monthly_shift_hours = checkin_data[0].monthly_shift_hours

def before_save(self,method):
    base_salary = 0
    max_gross_pay = 0
    max_deduction = 0
    # total_earnings = {}
    # total_deductions = {}

    updated_fields = {}

    employee = self.employee
    posting_date =  self.posting_date
    shift_hrs = self.custom_monthly_shift_hours
    incentive_hrs = self.custom_incentive_hours
    custom_late_in = self.custom_late_in
    custom_early_out = self.custom_early_out
    custom_short_mins = self.custom_short_mins

    def_precision = frappe.get_precision(
        "Salary Detail", "amount"
    ) if frappe.get_precision("Salary Detail", "amount") > 0 else frappe.get_precision("System Settings", "currency_precision")

    employee_details = frappe.db.get_value("Employee", {
        'name': employee
        }, ["allow_pf", "pf_calculation"], as_dict=1)

    assign_structure = frappe.get_all("Salary Structure Assignment",filters={
        "employee":employee,"docstatus":1, "from_date":("<", posting_date)
    },fields=[
        "salary_structure","base"
    ],order_by="from_date desc",limit=1)

    base_salary = assign_structure[0].base

    replacements = {
        "base": flt(base_salary, def_precision),
        "gross_pay": flt(self.gross_pay, def_precision),
        "payment_days": flt(self.payment_days, def_precision),
        "total_working_days": flt(self.total_working_days, def_precision),
        "custom_monthly_shift_hours": flt(shift_hrs, 2),
        "custom_incentive_hours": flt(incentive_hrs, 2),
        "custom_late_in": flt(custom_late_in, 2),
        "custom_early_out": flt(custom_early_out, 2),
        "custom_short_mins": flt(custom_short_mins, 2),
        "allow_pf": employee_details.get('allow_pf'),
        "pf_calculation": "'" + str(employee_details.get('pf_calculation')) + "'"
    }

    salary_structure = frappe.get_doc("Salary Structure", {'name': self.salary_structure})

    for i in salary_structure.earnings:
        earning_query = f"""SELECT amount FROM `tabSalary Detail`
                    WHERE parent = '{self.name}'
                    and salary_component='{i.salary_component}'
                """
        earning_sql = frappe.db.sql(earning_query, as_dict=1)
        if earning_sql:
            actual_earn_amount = earning_sql[0].amount
        else:
            actual_earn_amount = 0

        if actual_earn_amount > 0:
            updated_formula = i.formula.replace("custom_working_hours", "custom_monthly_shift_hours")
            for old_field, new_field in replacements.items():
                updated_formula = updated_formula.replace(old_field, str(new_field))
            try:
                max_value = flt(eval(updated_formula, {}, updated_fields), def_precision)
                updated_fields[i.abbr] = max_value

            except Exception as e:
                frappe.msgprint(f"Error evaluating formula for {i.abbr}: {e}")
        else:
            updated_fields[i.abbr] = 0


    if updated_fields:
        for earnings_abbr, total_earn in updated_fields.items():
            if total_earn != 0:
                salary_componant = frappe.db.get_value("Salary Component", {
                    'salary_component_abbr' : earnings_abbr,
                    'disabled' : 0
                }, "name")
                for row in self.earnings:
                    if salary_componant == row.salary_component:
                        row.custom_max_amount = flt(total_earn)
                        max_gross_pay += row.custom_max_amount

        self.custom_hns_max_gross_pay = max_gross_pay

    for j in salary_structure.deductions:
        print("Line 104:", j.salary_component)

        deduction_query = f"""SELECT amount FROM `tabSalary Detail`
                    WHERE parent = '{self.name}'
                    and salary_component='{j.salary_component}'
                """
        deduction_sql = frappe.db.sql(deduction_query, as_dict=1)

        if deduction_sql:
            actual_deduct_amount = deduction_sql[0].amount
        else:
            actual_deduct_amount = 0

        if actual_deduct_amount > 0:
            updated_formula = j.formula.replace("custom_working_hours", "custom_monthly_shift_hours")
            for old_field, new_field in replacements.items():
                updated_formula = updated_formula.replace(old_field, str(new_field))
            # print("Line 118:", updated_formula)
            try:
                updated_fields[j.abbr] = eval(updated_formula, {}, updated_fields)
            except Exception as e:
                frappe.msgprint(f"Error evaluating formula for {j.abbr}: {e}")
                print(f"Error evaluating formula for {j.abbr}: {e}")
        else:
            updated_fields[j.abbr] = 0

    if updated_fields:
        for earnings_abbr, total_deduct in updated_fields.items():
            if total_deduct != 0:
                salary_componant = frappe.db.get_value("Salary Component", {
                    'salary_component_abbr' : earnings_abbr,
                    'disabled' : 0
                }, "name")
                for row in self.deductions:
                    if salary_componant == row.salary_component:
                        row.custom_max_amount = flt(total_deduct)
                        max_deduction += row.custom_max_amount

        self.custom_hns_max_deduction = max_deduction
    set_late_early_min(self)

        
def set_late_early_min(self):
    emp_check_summary_dt = frappe.db.get_all("Hns Employee Checkin Summary", filters={"date":["between", (self.start_date, self.end_date)],"employee_code":self.employee}, fields=["employee_code", "sum(short_min)short_min", "sum(late_in)late_in", "sum(early_out)early_out"])
    if emp_check_summary_dt:
        self.custom_late_in = emp_check_summary_dt[0].late_in
        self.custom_early_out = emp_check_summary_dt[0].early_out
        self.custom_short_mins = emp_check_summary_dt[0].short_min
        actual_no_of_days = date_diff(getdate(self.end_date), getdate(self.start_date)) + 1
        working_days = actual_no_of_days
        if not cint(frappe.get_cached_value("Employee", "custom_include_holidays_in_total_no_of_working_days")):
            holidays = get_holiday_dates_for_employee(
                self.employee, getdate(self.start_date), getdate(self.end_date)
            )
            working_days -= len(holidays)
        self.custom_hns_working_days = working_days
        
def get_holiday_dates_for_employee(employee, start_date, end_date):
	"""return a list of holiday dates for the given employee between start_date and end_date"""
	# return only date
	holidays = get_holidays_for_employee(employee, start_date, end_date)

	return [cstr(h.holiday_date) for h in holidays]


def get_holidays_for_employee(employee, start_date, end_date, raise_exception=True, only_non_weekly=False):
	"""Get Holidays for a given employee

	`employee` (str)
	`start_date` (str or datetime)
	`end_date` (str or datetime)
	`raise_exception` (bool)
	`only_non_weekly` (bool)

	return: list of dicts with `holiday_date` and `description`
	"""
	holiday_list = get_holiday_list_for_employee(employee, raise_exception=raise_exception)

	if not holiday_list:
		return []

	filters = {"parent": holiday_list, "holiday_date": ("between", [start_date, end_date]),"weekly_off":1}

	if only_non_weekly:
		filters["weekly_off"] = False

	holidays = frappe.get_all(
		"Holiday", fields=["description", "holiday_date"], filters=filters, order_by="holiday_date"
	)

	return holidays        