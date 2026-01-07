// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt



function set_css (frm) {
    let el = document.querySelectorAll('[data-fieldname="get_data"]')[1].style.backgroundColor ="lightblue";	
	let el1 = document.querySelectorAll('[data-fieldname="update_data"]')[1].style.backgroundColor ="lightblue";		
}

frappe.ui.form.on('Biometric_Punch_Data', {
	
	onload: function(frm) {
		
		frm.get_field('details').grid.cannot_add_rows = true;

		frm.fields_dict['biometric_name'].get_query = function(doc) {
			return {
				filters: {
					"disabled": '0'
				}
			}
		}		
		
	},	


	get_data: function(frm){
		frm.clear_table("details");
		frm.refresh_fields("details");
		frappe.call({
			method:"Get_Data",
			doc:frm.doc,
			callback:function(r){
				console.log(r.message)
				if (r.message){                    
					frm.refresh_fields("details");                
				}
			}
		});
	},	

	update_data: function(frm){
		frappe.call({
			method:"Update_Data",
			doc:frm.doc,
			callback:function(r){
				if (r.message){                    
					frm.refresh_fields("details");               
				}                 
			}
		});
	},

	
	refresh(frm){

		if (frm.doc.docstatus==0){
            set_css(frm);			
        };

		
		frm.set_df_property("punch_fr_date", "read_only", frm.is_new() ? 0 : 1)
		frm.set_df_property("punch_to_date", "read_only", frm.is_new() ? 0 : 1)
		frm.set_df_property("biometric_name", "read_only", frm.is_new() ? 0 : 1)
		frm.set_df_property("naming_series", "read_only", frm.is_new() ? 0 : 1)
		frm.set_df_property("get_data", "read_only", frm.is_new() ? 0 : 1)
		
		// for (var i = 0; i < cur_frm.doc.details.length; i++) {
		// 	if (cur_frm.doc.details[i].time) {				
		// 		document.querySelectorAll('[data-fieldname="time"]')[i].style.backgroundColor ="lightblue";				
		// 	}
		// }		

	},
	
	before_save:function(frm){
        frappe.call({
			method:"Insert_Data",
			doc:frm.doc,
			callback:function(r){
				if (r.message){
					frm.refresh_fields("details")                    
				}
			}
		});
    }

});
