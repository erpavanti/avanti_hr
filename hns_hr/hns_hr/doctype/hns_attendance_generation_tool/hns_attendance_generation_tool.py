# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import get_first_day, get_last_day, date_diff, flt, format_date, add_days
# from erpnext.accounts.utils import get_fiscal_year
import datetime
from frappe.model.document import Document

class HnsAttendanceGenerationTool(Document):
	
	@frappe.whitelist()
	def generate_attendance(doc):
		nos_employees = 0
		conditions = " AND 1=1"

		month_no = datetime.datetime.strptime(doc.month, "%B").month

		from_date = get_first_day(f"{doc.year}-{month_no:02d}-01")
		till_date = get_last_day(f"{doc.year}-{month_no:02d}-01")

		# from_date = doc.from_date if doc.from_date else get_fiscal_year(date=getdate(), as_dict=True).year_start_date
		# till_date = doc.till_date if doc.till_date else getdate()		

		month_start_date = get_first_day(str(from_date))
		month_end_date = get_last_day(str(till_date))
		month_days = (date_diff(month_end_date, month_start_date) + 1)

		if doc.shift:
			conditions += f" AND t1.shift = '{doc.shift}'"

		if doc.department:
			conditions += f" AND t2.department = '{doc.department}'"

		if doc.employee:
			conditions += f" AND t1.employee_code = '{doc.employee}'"

		if doc.attendance_type:
			conditions += f" AND t1.date >= '{from_date}' and t1.date <= '{till_date}'"
			# if doc.attendance_type == 'Insert':
			# 	conditions += " and t1.attendance_id IS NULL"

			# elif doc.attendance_type == 'Update':
			# 	conditions += " and t1.attendance_id IS NOT NULL"

		checkin_query = f"""SELECT 
								t1.name,
								t1.company,
								t1.employee_code,
								t1.employee_name,
								t1.date,
								t1.shift,
								t1.first_in,
								t1.last_out,
								t1.present_hours,
								t1.approved_overtime_hours,
								t1.late_in,
								t1.early_out,
								t1.attendance_id,
								t2.custom_payroll_category as payroll_category
							FROM 
								`tabHns Employee Checkin Summary` as t1
							LEFT JOIN `tabEmployee` as t2 ON t1.employee_code=t2.name
							WHERE t2.status='Active'
							AND t1.log_type in ("Present", "Absent", "Absent-Weekly Off", "Absent-Holiday")
							{conditions}"""
		# print("Line 62:", checkin_query)
		checkin_summary = frappe.db.sql(checkin_query, as_dict=1)

		if checkin_summary:
			# print("Line 65:", checkin_summary)
			late_in_idx = 0
			early_out_idx = 0
			gross_penalty = 0
			gross_penalty_date = ""
			penalty_employees = []
			late_in_penalty_dates = []
			early_out_penalty_dates = []
			missing_salary_stucture = []
			missing_payroll_category = []
			calculate_lete_penalty = False
			calculate_early_penalty = False

			for record in checkin_summary:
				present_min = 0
				leave_type = ''
				sandwich_leave = 0
				calculate_lete_penalty = False
				calculate_early_penalty = False
				if record.employee_code not in penalty_employees:
					late_in_penalty_dates = []
					early_out_penalty_dates = []
					late_in_idx = 0
					early_out_idx = 0
					gross_penalty = 0
					gross_penalty_date = ""
					penalty_employees.append(record.employee_code)

				if record.payroll_category:
					present_min = round(float(record.present_hours)*60)
					timing_query = f"""SELECT 
											t1.name as payroll_category,
											t1.apply_sandwich_weekoffholiday as sandwich_leave,
											t2.min_time,
											t2.attendance_status,
											t2.leave_type
										FROM 
											`tabHns Payroll Parameters` as t1
										LEFT JOIN `tabHns Payroll Parameter Detail` as t2 ON t1.name=t2.parent
										WHERE t1.name='{record.payroll_category}'
										AND t1.disable=0
										AND t2.min_time >= '{present_min}'
										ORDER BY t2.min_time
										LIMIT 1"""
					# print("Line 94:", timing_query)
					non_present_data = frappe.db.sql(timing_query, as_dict=1)
					if non_present_data:
						# print("Line 118:", non_present_data[0].attendance_status)
						attendance_status = non_present_data[0].attendance_status
						leave_type = non_present_data[0].leave_type
						sandwich_leave = non_present_data[0].sandwich_leave
      
						args = frappe._dict(
							company = record.company,
							employee = record.employee_code,
							attendance_date = record.date,
							status = attendance_status,
							leave_type = leave_type,
							working_hours = record.present_hours,
							custom_overtime_hours = record.approved_overtime_hours,
							docstatus = 1,
       						name = record.name,
							sandwich_leave = sandwich_leave
						)
						attendance_changes = validate_attendance(args)
						if attendance_changes:
							nos_employees += 1
					# elif not non_present_data:
					else:
						attendance_status = "Present"
						leave_type = ""
						sandwich_leave = frappe.get_cached_value("Hns Payroll Parameters", record.payroll_category, "apply_sandwich_weekoffholiday")
						args = frappe._dict(
							company = record.company,
							employee = record.employee_code,
							attendance_date = record.date,
							status = attendance_status,
							leave_type = leave_type,
							working_hours = record.present_hours,
							custom_overtime_hours = record.approved_overtime_hours,
							docstatus = 1,
							name = record.name,
							sandwich_leave = sandwich_leave
						)
						attendance_changes = validate_attendance(args)
						if attendance_changes:
							nos_employees += 1

						salary_component = ''
						grace_mode = ''
						grace_days = 0
						fraction_of_daily_salary_per_leave = 0

						if record.late_in > 0 or record.early_out > 0:
							if record.late_in > 0:
								late_in_query = f"""SELECT 
														t1.name as payroll_category
														,t2.penalty_base
														,t2.grace_days
														,t2.threshold_minutes
														,t2.salary_component
														,t2.grace_mode
														,t2.fraction_of_daily_salary_per_leave
													FROM 
														`tabHns Payroll Parameters` as t1
													LEFT JOIN `tabHns Payroll Penalty Detail` as t2 ON t1.name=t2.parent
													WHERE t1.name='{record.payroll_category}'
													AND t2.penalty_base='Late In'
													LIMIT 1
												"""
								# print("Line No 165 : ", late_in_query)
								late_in_data = frappe.db.sql(late_in_query, as_dict=1)
								if late_in_data:
									threshold_minutes = late_in_data[0].threshold_minutes
									if record.late_in > threshold_minutes:
										salary_component = late_in_data[0].salary_component
										grace_mode = late_in_data[0].grace_mode
										grace_days = int(late_in_data[0].grace_days) + 1
										fraction_of_daily_salary_per_leave = late_in_data[0].fraction_of_daily_salary_per_leave or 0
										calculate_lete_penalty = True
										late_in_idx += 1
							elif record.late_in <= 0 and record.early_out > 0:
								early_out_query = f"""SELECT 
														t1.name as payroll_category
														,t2.penalty_base
														,t2.grace_days
														,t2.threshold_minutes
														,t2.salary_component
														,t2.grace_mode
														,t2.fraction_of_daily_salary_per_leave
													FROM 
														`tabHns Payroll Parameters` as t1
													LEFT JOIN `tabHns Payroll Penalty Detail` as t2 ON t1.name=t2.parent
													WHERE t1.name='{record.payroll_category}'
													AND t2.penalty_base='Early Out'
													LIMIT 1
												"""
								early_out_data = frappe.db.sql(early_out_query, as_dict=1)
								if early_out_data:
									threshold_minutes = early_out_data[0].threshold_minutes
									if record.early_out > threshold_minutes:
										salary_component = early_out_data[0].salary_component
										grace_mode = early_out_data[0].grace_mode
										grace_days = int(early_out_data[0].grace_days) + 1
										fraction_of_daily_salary_per_leave = early_out_data[0].fraction_of_daily_salary_per_leave or 0
										calculate_early_penalty = True
										early_out_idx += 1
							
							if calculate_lete_penalty or calculate_early_penalty:
								ssa_query = f"""SELECT 
													ssa.name as salary_sructure_assign
													,ssa.base as base
												FROM `tabSalary Structure Assignment` as ssa
												WHERE ssa.employee='{record.employee_code}'
												AND ssa.from_date <= '{month_start_date}'
												AND ssa.from_date <= '{month_end_date}'
												ORDER BY ssa.from_date
												LIMIT 1
											"""
								ssa_data = frappe.db.sql(ssa_query, as_dict=1)
								if ssa_data:
									penalty_amount = round(
										(flt(ssa_data[0].base)*flt(fraction_of_daily_salary_per_leave))/flt(month_days)
									)
									
									if grace_mode and grace_mode == 'Penalty Every Recurrence':
										if (
											calculate_lete_penalty and record.late_in > 0 and late_in_idx != 0 and late_in_idx % grace_days == 0
										) or (
												calculate_early_penalty and record.late_in <= 0 and record.early_out > 0 and early_out_idx != 0 and early_out_idx % grace_days == 0
											):
											gross_penalty += penalty_amount
											if not frappe.db.exists("Additional Salary", {
												'employee' : record.employee_code,
												'payroll_date' : month_end_date,
											}):
												deduct_salary = frappe.new_doc("Additional Salary")
												deduct_salary.employee = record.employee_code
												deduct_salary.payroll_date = month_end_date
												deduct_salary.salary_component = salary_component
												deduct_salary.amount = gross_penalty
												gross_penalty_date = format_date(str(record.date),'dd-mm-yyyy')
												deduct_salary.custom_penalty_dates = gross_penalty_date
												deduct_salary.save()
												# gross_penalty = 0
											else:
												ex_deduct_sal = frappe.get_doc("Additional Salary", {
													'employee' : record.employee_code,
													'payroll_date' : month_end_date,
												})
												ex_deduct_sal.amount = gross_penalty
												if ex_deduct_sal.custom_penalty_dates and gross_penalty_date:
													gross_penalty_date += f" , {format_date(str(record.date),'dd-mm-yyyy')}"
													ex_deduct_sal.custom_penalty_dates = gross_penalty_date
												else:
													gross_penalty_date = record.date
													ex_deduct_sal.custom_penalty_dates = gross_penalty_date
												ex_deduct_sal.save(ignore_version=True)
											if record.late_in > 0 and late_in_idx != 0 and late_in_idx % grace_days == 0:
												late_in_idx = 0
											if record.late_in <= 0 and record.early_out and early_out_idx != 0 and early_out_idx % grace_days == 0:
												early_out_idx = 0

									elif grace_mode and grace_mode == 'Penalty Every Time After Threshold':
										if (calculate_lete_penalty and record.late_in > 0 and late_in_idx >= grace_days) or (
											calculate_early_penalty and record.late_in <= 0 and record.early_out > 0 and early_out_idx >= grace_days
										):
											gross_penalty += penalty_amount
											if not frappe.db.exists("Additional Salary", {
												'employee' : record.employee_code,
												'payroll_date' : month_end_date,
											}):
												deduct_salary = frappe.new_doc("Additional Salary")
												deduct_salary.employee = record.employee_code
												deduct_salary.payroll_date = month_end_date
												deduct_salary.salary_component = salary_component
												deduct_salary.amount = gross_penalty
												deduct_salary.overwrite_salary_structure_amount = 0
												# deduct_salary.custom_penalty_dates = record.date
												gross_penalty_date = format_date(str(record.date),'dd-mm-yyyy')
												deduct_salary.custom_penalty_dates = gross_penalty_date
												deduct_salary.save()
											else:
												ex_deduct_sal = frappe.get_doc("Additional Salary", {
													'employee' : record.employee_code,
													'payroll_date' : month_end_date,
												})
												ex_deduct_sal.amount = gross_penalty
												if ex_deduct_sal.custom_penalty_dates and gross_penalty_date:
													gross_penalty_date += f" , {format_date(str(record.date),'dd-mm-yyyy')}"
													ex_deduct_sal.custom_penalty_dates + gross_penalty_date
												else:
													gross_penalty_date = format_date(str(record.date),'dd-mm-yyyy')
													ex_deduct_sal.custom_penalty_dates = gross_penalty_date
												ex_deduct_sal.save(ignore_version=True)
									elif grace_mode and grace_mode == 'Grace Penalty After Recurrence':
										if calculate_lete_penalty and record.late_in > 0 and late_in_idx < grace_days:
											late_in_penalty_dates.append({
												record.date : penalty_amount
											})
										elif late_in_penalty_dates and calculate_lete_penalty and record.late_in > 0 and late_in_idx % grace_days == 0:
											late_in_penalty_dates.append({
												record.date : penalty_amount
											})
											for index, date in enumerate(late_in_penalty_dates):
												gross_penalty += flt(next(iter(date.values())))
												if not frappe.db.exists("Additional Salary", {
													'employee' : record.employee_code,
													'payroll_date' : month_end_date,
												}):
													deduct_salary = frappe.new_doc("Additional Salary")
													deduct_salary.employee = record.employee_code
													deduct_salary.payroll_date = month_end_date
													deduct_salary.salary_component = salary_component												
													deduct_salary.amount = gross_penalty
													deduct_salary.overwrite_salary_structure_amount = 0
													gross_penalty_date = format_date(str(next(iter(date))),'dd-mm-yyyy')
													deduct_salary.custom_penalty_dates = gross_penalty_date
													deduct_salary.save()
												else:
													ex_deduct_sal = frappe.get_doc("Additional Salary", {
														'employee' : record.employee_code,
														'payroll_date' : month_end_date,
													})
													ex_deduct_sal.amount = gross_penalty
													if ex_deduct_sal.custom_penalty_dates and gross_penalty_date:
														gross_penalty_date += f" , {format_date(str(next(iter(date))),'dd-mm-yyyy')}"
														ex_deduct_sal.custom_penalty_dates = gross_penalty_date
													else:
														gross_penalty_date = format_date(str(next(iter(date))),'dd-mm-yyyy')
														ex_deduct_sal.custom_penalty_dates = gross_penalty_date
													ex_deduct_sal.save(ignore_version=True)
											late_in_penalty_dates = []
											late_in_idx = 0

										elif calculate_early_penalty and record.early_out > 0 and early_out_idx != 0 and early_out_idx < grace_days:
											early_out_penalty_dates.append({
												record.date : penalty_amount
											})
										elif calculate_early_penalty and early_out_penalty_dates and record.early_out > 0 and early_out_idx % grace_days == 0:
											early_out_penalty_dates.append({
												record.date : penalty_amount
											})
											for index, date in enumerate(early_out_penalty_dates):
												gross_penalty += flt(next(iter(date.values())))
												if not frappe.db.exists("Additional Salary", {
													'employee' : record.employee_code,
													'payroll_date' : month_end_date,
												}):
													deduct_salary = frappe.new_doc("Additional Salary")
													deduct_salary.employee = record.employee_code
													deduct_salary.payroll_date = month_end_date
													deduct_salary.salary_component = salary_component
													deduct_salary.amount = gross_penalty
													deduct_salary.overwrite_salary_structure_amount = 0
													gross_penalty_date = format_date(str(next(iter(date))),'dd-mm-yyyy')
													deduct_salary.custom_penalty_dates = gross_penalty_date
													deduct_salary.save()
												else:
													ex_deduct_sal = frappe.get_doc("Additional Salary", {
														'employee' : record.employee_code,
														'payroll_date' : month_end_date,
													})
													ex_deduct_sal.amount = gross_penalty
													if ex_deduct_sal.custom_penalty_dates and gross_penalty_date:
														gross_penalty_date += f" , {format_date(str(next(iter(date))),'dd-mm-yyyy')}"
														ex_deduct_sal.custom_penalty_dates = gross_penalty_date
													else:
														gross_penalty_date = format_date(str(next(iter(date))),'dd-mm-yyyy')
														ex_deduct_sal.custom_penalty_dates = gross_penalty_date
													ex_deduct_sal.save(ignore_version=True)
											early_out_penalty_dates = []
											early_out_idx = 0
								elif not ssa_data:
									if record.employee_name not in missing_salary_stucture:
										missing_salary_stucture.append(record.employee_name)									
									continue

				elif not record.payroll_category and record.employee_name not in missing_payroll_category:
					missing_payroll_category.append(record.employee_name)

			if missing_payroll_category:
				for employee in missing_payroll_category:
					frappe.msgprint(
						f"Payroll Category Missing for Employee : <b>{employee}</b>"
					)
			if missing_salary_stucture:
				for employee in missing_salary_stucture:
					frappe.msgprint(
						f"Salary Structure Assignment Missing for Employee : <b>{employee}</b> <br>\
						For Date Between {month_start_date} and {month_end_date}"
					)
		return nos_employees
	
def validate_attendance(args):
	attendance_filter = {
		'company' : args.company,
		'employee' : args.employee,
		'attendance_date' : args.attendance_date,
		'docstatus' : args.docstatus,
	}
	
	if frappe.db.exists("Attendance", attendance_filter):
		update_attendance_flag = update_attendance(args)
		return update_attendance_flag
		
	attendance_filter['docstatus'] = 0
	args['docstatus'] = 0
	if frappe.db.exists("Attendance", attendance_filter):
		update_attendance_flag = update_attendance(args)
		return update_attendance_flag
	
	if not frappe.db.exists("Attendance", attendance_filter):
		status = args.status
		w_hours = args.working_hours
		if args.sandwich_leave == 1:
			attend_date = args.attendance_date
			next_day = add_days(attend_date, 1)
			previous_day = add_days(attend_date, -1)
			prev_data = frappe.db.get_value("Hns Employee Checkin Summary", {"employee_code": args.employee, "date":previous_day}, ["is_holiday", "is_absent"], as_dict=1)
			next_data = frappe.db.get_value("Hns Employee Checkin Summary", {"employee_code": args.employee, "date":next_day}, ["is_holiday", "is_absent"], as_dict=1)
			attend_data = frappe.db.get_value("Hns Employee Checkin Summary", {"employee_code": args.employee, "date":attend_date}, ["is_holiday", "is_absent"], as_dict=1)
			if prev_data and prev_data.is_absent == 1 and next_data and next_data.is_absent == 1 and attend_data and attend_data.is_holiday == 1:
				status = "Absent"
				w_hours = 0.0
    
		new_doc = frappe.new_doc("Attendance")
		new_doc.employee = args.employee
		new_doc.attendance_date = args.attendance_date
		new_doc.working_hours = w_hours
		new_doc.custom_overtime_hours = args.custom_overtime_hours
		new_doc.status = status
		new_doc.leave_type = args.leave_type
		new_doc.company = args.company
		new_doc.save()
		new_doc.submit()
		frappe.db.set_value(new_doc.doctype, {'name' : new_doc.name}, "leave_type", args.leave_type, update_modified=False)
  
		att_upd = {"attendance_id": new_doc.name}
  
		if new_doc.leave_application:
			leave_paid_hours,hours_upd_flag,leave_paid_ot_hours = set_paid_leave_present_hours(new_doc.leave_application,new_doc.shift,new_doc.attendance_date,args.name)
			if hours_upd_flag:
				att_upd["present_hours"] = leave_paid_hours
				if leave_paid_ot_hours>0:
					att_upd["actual_overtime_hours"] = leave_paid_ot_hours
	
			att_upd["late_in"] = 0
			att_upd["early_out"] = 0
			att_upd["short_min"] = 0

		if args.sandwich_leave == 1:
			attend_date = args.attendance_date
			next_day = add_days(attend_date, 1)
			previous_day = add_days(attend_date, -1)
			prev_data = frappe.db.get_value("Hns Employee Checkin Summary", {"employee_code": args.employee, "date":previous_day}, ["is_holiday", "is_absent"], as_dict=1)
			next_data = frappe.db.get_value("Hns Employee Checkin Summary", {"employee_code": args.employee, "date":next_day}, ["is_holiday", "is_absent"], as_dict=1)
			attend_data = frappe.db.get_value("Hns Employee Checkin Summary", {"employee_code": args.employee, "date":attend_date}, ["is_holiday", "is_absent"], as_dict=1)
			if prev_data and prev_data.is_absent == 1 and next_data and next_data.is_absent == 1 and attend_data and attend_data.is_holiday == 1:
				att_upd["present_hours"] = 0.0
   
		frappe.db.set_value("Hns Employee Checkin Summary",
			{
				'employee_code' : args.employee,
				'date' : args.attendance_date
			},
		att_upd)		
		
		return True
  
def update_attendance(doc_args):
	# print("Line no 472 : ", doc_args)
	attendance_filter = {
		'employee': doc_args.employee,
		'company': doc_args.company,
		'attendance_date': doc_args.attendance_date,
		'docstatus': doc_args.docstatus
	}
	attendance_details = frappe.db.get_value("Attendance", attendance_filter, [
		"name", "employee", "employee_name",
		"attendance_date","docstatus",
		"status","leave_type",
		"working_hours", "custom_overtime_hours","leave_application","shift"
	], as_dict=1)

	updated_overtime_hours = doc_args.custom_overtime_hours if doc_args.custom_overtime_hours else 0

	exists_working_hours = attendance_details.working_hours if attendance_details.working_hours else 0
	exists_overtime_hours = attendance_details.custom_overtime_hours if attendance_details.custom_overtime_hours else 0
	exists_leave_type = attendance_details.leave_type if attendance_details.leave_type else ''

	if (exists_working_hours != doc_args.working_hours) or (
		exists_overtime_hours != updated_overtime_hours) or (
		attendance_details.status != doc_args.status) or (
		doc_args.leave_type if not exists_leave_type else exists_leave_type != doc_args.leave_type):

		if attendance_details.docstatus == 1:
			frappe.db.set_value("Attendance", attendance_details.name,
				{
					"working_hours" : doc_args.working_hours,
					"custom_overtime_hours" : updated_overtime_hours,
					"status" : doc_args.status,
					"leave_type" : doc_args.leave_type
				}, update_modified=False)
   
			att_upd = {
       			"attendance_id": attendance_details.name				
			}
			if attendance_details.leave_application:
				# print("Line 486 ",attendance_details.leave_application)
				# print("Line 487 ",attendance_details.shift)
				leave_paid_hours,hours_upd_flag,leave_paid_ot_hours = set_paid_leave_present_hours(attendance_details.leave_application,attendance_details.shift,attendance_details.attendance_date,doc_args.name)
				if hours_upd_flag:
					att_upd["present_hours"] = leave_paid_hours
					if leave_paid_ot_hours>0:
						att_upd["actual_overtime_hours"] = leave_paid_ot_hours
			
				att_upd["late_in"] = 0
				att_upd["early_out"] = 0
				att_upd["short_min"] = 0

			frappe.db.set_value("Hns Employee Checkin Summary",
				{
					'employee_code' : doc_args.employee,
					'date' : doc_args.attendance_date
				}, att_upd)
			# return True
		
		if attendance_details.docstatus == 0:
			attendance_doc = frappe.get_doc("Attendance", attendance_details.name)
			attendance_doc.working_hours = doc_args.working_hours
			attendance_doc.custom_overtime_hours = doc_args.custom_overtime_hours
			attendance_doc.status = doc_args.status
			attendance_doc.leave_type = doc_args.leave_type
			attendance_doc.save()
			attendance_doc.submit()

			if not attendance_doc.leave_type and doc_args.leave_type:
				frappe.db.set_value(attendance_doc.doctype, {'name':attendance_doc.name}, "leave_type", doc_args.leave_type, update_modified=False)

			frappe.db.set_value("Hns Employee Checkin Summary", 
				{
					'employee_code' : doc_args.employee,
					'date' : doc_args.attendance_date
				},
			"attendance_id", attendance_doc.name)

		return True
	else:
		frappe.db.set_value("Hns Employee Checkin Summary",
			{
				'employee_code' : doc_args.employee,
				'date' : doc_args.attendance_date
			},
		"attendance_id", attendance_details.name, update_modified=False)
		return False


def set_paid_leave_present_hours(mleave_type,shift_type,attendance_date,emp_summary_id):
	half_day_flag = False
	ot_hours = 0
	if mleave_type:
		leave_det = frappe.db.sql(f"""
			select l.name,l.half_day,half_day_date from `tabLeave Application` l
			inner join `tabLeave Type` lt on l.leave_type = lt.name
			where lt.is_lwp=0
			and l.name = '{mleave_type}'
		""",as_dict=True
		)
		if leave_det and shift_type:
			shift_details = frappe.db.get_value("Shift Type",{
				"name": shift_type
			},[
				"holiday_list", "start_time", "end_time"
			],as_dict=1)

			if shift_details:
				shift_start_time = shift_details.get('start_time')
				shift_end_time = shift_details.get('end_time')
				
				shift_start_seconds = shift_details.get('start_time').total_seconds()
				shift_start_hours = shift_start_seconds/3600

				shift_end_seconds = shift_details.get('end_time').total_seconds()
				shift_end_hours = shift_end_seconds/3600

				if shift_start_time > shift_end_time:
					shift_hours = (shift_start_hours - shift_end_hours)
				else:
					shift_hours = (shift_end_hours - shift_start_hours)
				
				prs_hours = shift_hours
				if leave_det and leave_det[0].get("half_day"):					
					if leave_det[0].get("half_day_date"):
						if leave_det[0].get("half_day_date") == attendance_date:
							prs_hours = shift_hours / 2
							half_day_flag =True
					else:
						prs_hours = shift_hours / 2
						half_day_flag =True
      
					if half_day_flag:
						emp_summary_prs_hrs = frappe.get_cached_value("Hns Employee Checkin Summary",emp_summary_id,"present_hours")

						tot_hours = emp_summary_prs_hrs + prs_hours
						if shift_hours > tot_hours:
							prs_hours = tot_hours
							ot_hours = 0
						else:
							ot_hours = tot_hours - shift_hours
							prs_hours = shift_hours
							
				return prs_hours,True,ot_hours

			else:
				return 0,False,ot_hours
		else:
			return 0,False,ot_hours
	else:
		return 0,False,ot_hours