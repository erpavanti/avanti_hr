// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

var shift_start = ""
var shift_end = ""

frappe.query_reports["Hns Employee Attendance Report"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"width": "200",
			"options": "Company",
		},
		{
			"fieldname":"from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"width": "80",	
			"reqd": 1,
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
			
		},
		{
			"fieldname":"to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"width": "80",
			"reqd": 1,
			"default": frappe.datetime.get_today()
		},
		{
			"fieldname": "employee",
			"label": __("Employee"),
			"fieldtype": "Link",
			"width": "80",
			"options": "Employee",
			get_query: () => {
				var company = frappe.query_report.get_filter_value('company');
				return {
					filters: {
						'company': company,
						'status':"Active"
					}
				};
			}
		
		},
		// {
		// 	"fieldname": "employee_name",
		// 	"label": __("Employee Name"),
		// 	"fieldtype": "Data",
		// 	"read_only": 1,
		// 	"depends_on": "employee",
	
		// },
	
		// {
		// 	"fieldname":"log_type",
		// 	"label": __("Log Type"),
		// 	"fieldtype": "Select",
		// 	"options": [
		// 		"",
		// 		{
		// 			label: __("IN"),
		// 			value: "IN",
		// 		},
		// 		{
		// 			label: __("OUT"),
		// 			value: "OUT",
		// 		}
		// 	],
		// 	"default": "IN"
		// },		
	

	],
	"formatter": function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		// console.log("line78",value)
		// var emp = frappe.query_report.get_filter_value('employee')
		// frappe.call({
		// 	method: 'frappe.client.get_value',
		// 	args: {
		// 		doctype : 'Employee Checkin',
		// 		filters : {
		// 			'employee' : emp,
		// 			// 'date' : data.date,
		// 		},
		// 		fieldname : ['shift_start', 'shift_end']
		// 	},
		// 	callback: function(rdata){
		// 		if (rdata.message){
		// 			// console.log("line95")
		// 			shift_start =(rdata.message.shift_start).slice(11)
		// 			shift_end = (rdata.message.shift_end).slice(11)
					
		// 			// return shift_start, shift_end
		// 		}
		// 	}
		// })

		// console.log("Line107",emp)
		if ( column.id == "employeecode") {
			// console.log("line106",value)
			frappe.call({
			method: 'frappe.client.get_value',
			args: {
				doctype : 'Employee Checkin',
				filters : {
					'employee' : value,
					// 'date' : data.date,
				},
				fieldname : ['shift_start', 'shift_end']
			},
			callback: function(rdata){
				if (rdata.message){
					// console.log("Line90",value)
					// console.log("line95",rdata.message)
					shift_start =(rdata.message.shift_start).slice(11)
					shift_end = (rdata.message.shift_end).slice(11)
					
					// return shift_start, shift_end
				}
			}
		})
		
		}
	
		if ( column.id == "first_in_time" && value > shift_start) {
			console.log("Line131",shift_start)
			console.log("Line108",value)
			value = "<span style='color:red'>" + value + "</span>";
		}
		if ( column.id == "last_out_time" && value < shift_end){
			// console.log(data.last_out_time, shift_end)
			value = "<span style='color:red;'>" + value + "</span>";
		}
		
		if (column.id == "total_hours" && value < "08:00"){
			value = "<span style='color:red;'>" + value + "</span>";
		}
		if (column.id == "total_hours" && value >= "10:00"){
			value = "<span style='color:green;'>" + value + "</span>";
		}
		if (column.id == "status" && value == "P" || value == "WO" || value == "PH"){
				value ="<span style = 'color:green;'>" + value + "</span>";
		}
		else if (value == "A"){
			value ="<span style = 'color:red;'>" + value + "</span>";
		}


		if (column.id == "remarks" && value == "Present" || value == "Sunday" || value == "PH"){
			value ="<span style = 'color:green;'>" + value + "</span>";
		}
		else if (value == "Absent"){
			value ="<span style = 'color:red;'>" + value + "</span>";
		}
	
		return value;

	}
};
