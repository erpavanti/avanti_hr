from frappe import _

def get_data():
	return {
		"fieldname": "custom_hns_manual_payroll_id",
		"transactions": [
			{"label": _("Journal Entry"), "items": ["Journal Entry"]},
		],
	}