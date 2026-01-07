# from . import __version__ as app_version

app_name = "hns_hr"
app_title = "HNS HR"
app_publisher = "hns.alpesh@gmail.com"
app_description = "HNS HR"
app_email = "hns.alpesh@gmail.com"
app_license = "MIT"


fixtures=[
    {"dt":"Custom Field", "filters": [["name", "in",(
        "Employee-department_category","Employee-custom_payroll_category",
        "Employee-allow_pf","Employee-pf_calculation",
        "Employee-aadhar_number",
        "Employee-custom_include_holidays_in_total_no_of_working_days",
        "Employee-custom_wedding_anniversary",
        "Employee-uan_number", "Employee-custom_allow_esi", "Employee-custom_esi_number",
        "Employee-custom_daily_conveyance_amount", "Employee-custom_daily_working_hours",
        "Employee-custom_salary_account",

        "Employee-custom_section_break_tgor5","Employee-custom_family_detail",
        "Employee-custom_employee_referral","Employee-custom_pf_basic",
        "Employee-custom_salary_type","Employee-custom_allow_ptax",
        "Employee-custom_employee_add_biometric","Employee-custom_employee_face_add_biometric",

        "Department-custom_copyto_all_company",

        "Shift Type-custom_max_last_out_time","Shift Type-custom_shift_category",

        "Employee Checkin-custom_breaks_mode","Employee Checkin-custom_biometric_device_name",
        "Employee Checkin-custom_section_break_voxv4",
        "Employee Checkin-custom_punch_details",
        "Employee Checkin-custom_punch_date","Employee Checkin-custom_punch_time",
        "Employee Checkin-custom_late_in_mins","Employee Checkin-custom_early_out_mins",
        "Employee Checkin-custom_attendance_details",
        "Employee Checkin-custom_hns_log_type","Employee Checkin-custom_present_mins",
        "Employee Checkin-custom_present_hours","Employee Checkin-custom_delta_mins",

        "Attendance-custom_attendance_category","Attendance-custom_attendance_remark",
        "Attendance-custom_overtime_hours",        

        "Payroll Employee Detail-custom_working_hours","Payroll Employee Detail-custom_overtime_hours",
        "Payroll Employee Detail-custom_shift_hours","Payroll Employee Detail-custom_monthly_shift_hours",
        "Payroll Employee Detail-custom_hns_working_days",

        "Salary Slip-custom_working_hours","Salary Slip-custom_incentive_hours",
        "Salary Slip-custom_shift_hours","Salary Slip-custom_monthly_shift_hours",
        "Salary Slip-custom_hns_max_gross_pay","Salary Slip-custom_hns_max_deduction",
        "Salary Slip-custom_late_in","Salary Slip-custom_early_out",
        "Salary Slip-custom_short_mins",
        "Salary Slip-custom_hns_working_days",
        

        "Salary Detail-custom_max_amount",

        "Holiday List-custom_week_of_month","Holiday List-custom_column_break_ogbnj",
        "Holiday List-custom_remove_from_holidays",

        "Job Offer-custom_section_break_3kyar","Job Offer-custom_salary",
        "Job Offer-custom_total_earning_amount","Job Offer-custom_column_break_iowvy",
        "Job Offer-custom_salary_structure","Job Offer-custom_diff_salary__total_earning_amount",
        "Job Offer-custom_section_break_kpgcx","Job Offer-custom_job_offer_ctc_breakup",
        "Salary Structure Assignment-custom_default",

        "Additional Salary-custom_penalty_dates",
        "Salary Component-custom_manual_payroll_field","Employee-custom_incentive_rate",
        
        "Lead-custom_followup_details","Lead-custom_section_break_e3foq",
        
        "Lead-custom_product_category","Lead-custom_product_category_template","Lead-custom_hns_lead_product_detail",
        "Additional Salary-custom_is_bonus", 
        
        "Journal Entry-custom_hns_manual_payroll_id",
        )
    ]]}
]

  

# Includes in <head>a
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/hns_hr/css/hns_hr.css"
# app_include_js = "/assets/hns_hr/js/hns_hr.js"

# include js, css files in header of web template
# web_include_css = "/assets/hns_hr/css/hns_hr.css"
# web_include_js = "/assets/hns_hr/js/hns_hr.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "hns_hr/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

doctype_js={ 
    "Employee": "public/js/custom_employee.js" ,
    "Department": "public/js/custom_department.js",
    "Shift Type": "public/js/custom_shift_type.js",
    "Employee Attendance Tool": "public/js/custom_employee_attendance_tool.js",
    "Additional Salary": "public/js/custom_additionalsalary.js",
    "Attendance": "public/js/custom_attendance.js",
    "Payroll Entry": "public/js/custom_payroll_entry.js",
    "Salary Slip": "public/js/custom_salary_slip.js",
    "Holiday List": "public/js/custom_holiday_list.js" ,
    "Job Offer": "public/js/custom_job_offer.js" ,
    "Employee Checkin": "public/js/custom_employee_checkin.js",
}
   
# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#	"methods": "hns_hr.utils.jinja_methods",
#	"filters": "hns_hr.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "hns_hr.install.before_install"
# after_install = "hns_hr.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "hns_hr.uninstall.before_uninstall"
# after_uninstall = "hns_hr.uninstall.after_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "hns_hr.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
#	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
#	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
#	"ToDo": "custom_app.overrides.CustomToDo"
# }
override_doctype_class = {
    "Employee Checkin": (        
        "hns_hr.hns_hr.overrides.custom_employee_checkin.EmployeeCheckin"
    ),
    "Attendance Request": (        
        "hns_hr.hns_hr.overrides.custom_attendance_request.AttendanceRequest"
    ),
    "Attendance": (
        "hns_hr.hns_hr.overrides.custom_attendance.Attendance"
    ),
    "Leave Application": (
        "hns_hr.hns_hr.overrides.leave_application.LeaveApplication"
    ),
    "Salary Slip": (        
        "hns_hr.hns_hr.overrides.custom_salary_slip.SalarySlip"
    )
}

after_migrate = ["hns_hr.parameter.add_para","hns_hr.setup.migrate.after_migrate"]

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
#	"*": {
#		"on_update": "method",
#		"on_cancel": "method",
#		"on_trash": "method"
#	}
# }
doc_events = {
	"Department": {                
        "before_save": "hns_hr.custom_department.before_save",        
	},
    "Employee Checkin": {                        
        "before_save": "hns_hr.custom_employee_checkin.before_save",
        "on_update": "hns_hr.custom_employee_checkin.on_update",
	},
    "Additional Salary": {
		"before_save": "hns_hr.custom_additonalsalary.before_save",
	},
    "Leave Application": {
		# "before_save": "hns_hr.custom_leave_application.on_submit",
		"on_submit": "hns_hr.custom_leave_application.on_submit",
	},
    "Attendance": {
		"before_submit": "hns_hr.custom_attendance.before_submit",
		"on_cancel": "hns_hr.custom_attendance.on_cancel",
		"on_trash": "hns_hr.custom_attendance.on_cancel",
	},
    "Salary Slip": {
		"before_validate": "hns_hr.custom_salary_slip.before_validate",
		"before_save": "hns_hr.custom_salary_slip.before_save"
	},
    "Journal Entry":{
        "on_cancel" : "hns_hr.journal_entry.on_cancel",
    }
}

# Scheduled Tasks
# ---------------

scheduler_events = {
    "cron": {
        "* * * * *": [
            "hns_hr.hns_hr.doctype.biometric_punch_data.biometric_punch_data.auto_biometric_data_post",
        ],
        "0 10 * * *": [
            "hns_hr.custom_scheduler_job.hns_employee_summary"
        ]
    },
    "Daily": [
        "hns_hr.custom_scheduler_job.hns_employee_summary_daily",
        "hns_hr.custom_scheduler_job.hns_employee_ot_request"
    ],
    "hourly":[
        "hns_hr.custom_scheduler_job.shift_time_set_in_checkin"
    ]
}
# scheduler_events = {
#	"all": [
#		"hns_hr.tasks.all"
#	],
#	"daily": [
#		"hns_hr.tasks.daily"
#	],
#	"hourly": [
#		"hns_hr.tasks.hourly"
#	],
#	"weekly": [
#		"hns_hr.tasks.weekly"
#	],
#	"monthly": [
#		"hns_hr.tasks.monthly"
#	],
# }

# Testing
# -------

# before_tests = "hns_hr.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#	"frappe.desk.doctype.event.event.get_events": "hns_hr.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#	"Task": "hns_hr.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["hns_hr.utils.before_request"]
# after_request = ["hns_hr.utils.after_request"]

# Job Events
# ----------
# before_job = ["hns_hr.utils.before_job"]
# after_job = ["hns_hr.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
#	{
#		"doctype": "{doctype_1}",
#		"filter_by": "{filter_by}",
#		"redact_fields": ["{field_1}", "{field_2}"],
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_2}",
#		"filter_by": "{filter_by}",
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_3}",
#		"strict": False,
#	},
#	{
#		"doctype": "{doctype_4}"
#	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [    
#     "hns_hr.monkey_patches.monkey_patches.apply_monkey_patches"
# ]

