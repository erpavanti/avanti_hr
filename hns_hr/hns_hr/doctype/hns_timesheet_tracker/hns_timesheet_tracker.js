// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Timesheet Tracker', {
	// project_code: function(frm) {
	// 	project_code(frm)
	// },

	// employee_code: function(frm){
	// 	project_code(frm)
	// },

	project_code:function(frm){
		if(frm.doc.project_code)
		{
			frappe.call({
				method:"get_data",
				doc:frm.doc,
				callback:function(r){
					if(r.message){
						frm.set_value('project',r.message)
					}
				}
			})
		}
	},
	
	employee_code:function(frm){
		if(frm.doc.employee_code)
		{
			frappe.call({
				method:"get_data1",
				doc:frm.doc,
				callback:function(r){
					if(r.message){
						frm.set_value('workers',r.message)
					}
				}
			})
		}
	},

	workers:function(frm){
		if(frm.doc.workers)
		{
			frappe.call({
				method:"get_temployee",
				doc:frm.doc,
				callback:function(r){
					if(r.message){
						frm.set_value('employee_code',r.message)
					}
				}
			})
		}
	},

	project:function(frm){
		if(frm.doc.project)
		{
			frappe.call({
				method:"get_tproject",
				doc:frm.doc,
				callback:function(r){
					if(r.message){
						frm.set_value('project_code',r.message)
					}
				}
			})
		}
	},

})

// function project_code(frm){
// 	console.log("line15")
// 	if(frm.doc.project_code)
// 	{
// 		frappe.call({
// 			method:"get_data",	
// 			doc:"frm.doc",
// 			callback:function(r){
// 				if(r.message){
// 					console.log("line 28",r.message)
// 					frm.set_value('project',r.message)
// 				}
// 			}
// 		})
// 	}
// }

