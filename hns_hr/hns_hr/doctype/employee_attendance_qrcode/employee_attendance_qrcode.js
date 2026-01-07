// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

function set_css (frm) {
	// let e2 = document.querySelectorAll('[data-fieldname="check_out"]')[1].style.backgroundColor ="red";
    // let el = document.querySelectorAll('[data-fieldname="check_in"]')[1].style.backgroundColor ="lightgreen";		
}


frappe.ui.form.on('Employee Attendance QRCode', {
	

	onload: function(frm) {
		var mode_html = frm.get_field("mode");
		frm.set_df_property('check_inout', 'label', 'Check Out')

		var cur_time = get_time();

		mode_html.set_value('<h2><p style="color: green;"> Check In '+ cur_time +'</p><h2>')

		let e2 = document.querySelectorAll('[data-fieldname="check_inout"]')[1].style.backgroundColor ="red"


		frm.get_field('details').grid.cannot_add_rows = true;		

		frm.get_field('today_late').grid.cannot_add_rows = true;
		frm.set_df_property('today_late', 'cannot_delete_rows', true);
		frm.get_field('in_office').grid.cannot_add_rows = true;
		frm.set_df_property('in_office', 'cannot_delete_rows', true);
		frm.get_field('out_office').grid.cannot_add_rows = true;
		frm.set_df_property('out_office', 'cannot_delete_rows', true);
		frm.get_field('absent').grid.cannot_add_rows = true;
		frm.set_df_property('absent', 'cannot_delete_rows', true);
		frm.get_field('present').grid.cannot_add_rows = true;		
		frm.set_df_property('present', 'cannot_delete_rows', true);
		
	},	

	
	check_inout: function(frm) {
		// console.log("Line 33")
		frm.set_value("log_type","IN")
		var mode_html = frm.get_field("mode");
		
		var cur_time = get_time();

		var btn_html = frm.get_field("check_inout");
		// console.log("Line 41",btn_html.df.label)
		if (btn_html.df.label == "Check In")
			{
				frm.set_df_property('check_inout', 'label', 'Check Out')
				let e2 = document.querySelectorAll('[data-fieldname="check_inout"]')[1].style.backgroundColor ="red";				
				mode_html.set_value('<h2><p style="color: green;"> Check In '+ cur_time +'</p><h2>')
				frm.set_value("log_type","IN")
			}
		else
			{
				frm.set_df_property('check_inout', 'label', 'Check In')
				frm.set_value("log_type","OUT")
				let e2 = document.querySelectorAll('[data-fieldname="check_inout"]')[1].style.backgroundColor ="lightgreen";
				mode_html.set_value('<h2><p style="color: red;"> Check Out '+ cur_time +'</p><h2>')
			}
			frm.fields_dict['employee'].set_focus();	
	},	

	
	
	employee: function(frm) {
		// console.log("employee")
		// attendance_save(frm)
		frappe.call({
			method:"save",
			doc:frm.doc,
			callback:function(r){
				if (r.message){                    
					frm.refresh_fields("details")
				}
				// frm.refresh_fields("details")
			},
		
		}	

		)
		
		frm.refresh_fields("details")

		var naming_html = frm.get_field("remark");		
		var cur_time = get_time();
		var mode_html = frm.get_field("mode");
			

		//  Commit
		// var btn_html = frm.get_field("check_inout");	
		// if (btn_html.df.label == "Check In")
		// 	{				
		// 		let e2 = document.querySelectorAll('[data-fieldname="check_inout"]')[1].style.backgroundColor ="lightgreen";
		// 	}
		// else
		// 	{
		// 		let e2 = document.querySelectorAll('[data-fieldname="check_inout"]')[1].style.backgroundColor ="red";
		// 	}
		// var mode_html = frm.get_field("mode")
		//  End Commit		

		
		frappe.model.get_value("Employee",{"name":frm.doc.employee},["employee_name"],function(a){
			if (a.employee_name)
				if (frm.doc.log_type == "IN")
					{
						frm.set_df_property('check_inout', 'label', 'Check Out')
						let e2 = document.querySelectorAll('[data-fieldname="check_inout"]')[1].style.backgroundColor ="red";
						mode_html.set_value('<h2><p style="color: green;"> Check In '+ cur_time +'</p><h2>');
						naming_html.set_value('<h3><p style="color: green;">Welcome '+a.employee_name+'</p><h3>')					
					}
				else
					{
						frm.set_df_property('check_inout', 'label', 'Check In')
						let e2 = document.querySelectorAll('[data-fieldname="check_inout"]')[1].style.backgroundColor ="lightgreen";
						mode_html.set_value('<h2><p style="color: red;"> Check Out '+ cur_time +'</p><h2>');
						naming_html.set_value('<h3><p style="color: red;">Bye Bye '+a.employee_name+'</p><h3>')					
					}
				frm.refresh_field("remark")
		})		
		
		frm.refresh_fields("today_late")            
		frm.refresh_fields("in_office")
		frm.refresh_fields("out_office")
		frm.refresh_fields("present")
		frm.refresh_fields("absent")	

		for (var i = 0; i < cur_frm.doc.present.length; i++) {
			if (cur_frm.doc.present[i].time) {
				let timeFieldElements = document.querySelectorAll('[data-fieldname="time"]');
				let el = timeFieldElements[i + 1];
				if (el) {
					if (cur_frm.doc.present[i].mode === "LATE") {
						el.style.backgroundColor = "#ff6347";
					} else {
						el.style.backgroundColor = "lightgreen";
					}
				}
			}
		}

		// for (var i = 0; i < cur_frm.doc.present.length; i++) {
		// 	if (cur_frm.doc.present[i].time) {
		// 		if (cur_frm.doc.present[i].mode === "LATE") {
		// 			document.querySelectorAll('[data-fieldname="time"]')[i+1].style.backgroundColor ="#ff6347";					
		// 		}
		// 		else
		// 		{
		// 			document.querySelectorAll('[data-fieldname="time"]')[i+1].style.backgroundColor ="lightgreen";					
		// 		}
		// 	}
		// }
		
		// var rows = document.getElementsByClassName("grid-row");
		// var relationshipDetails = frm.doc.details;

		// for (var i = 1; i < rows.length; i++) {
		// 	rows[i].style.backgroundColor = ""; // Reset color for all rows

		// 	if (relationshipDetails && relationshipDetails[i-2]) {
		// 		var relation_field = relationshipDetails[i-2].relationship;
		// 		console.log(`${relation_field} ${i}`);

		// 		if (relation_field === "Father") {
		// 		rows[i].style.backgroundColor = "cadetblue";
		// 		} else if (relation_field === "Mother") {
		// 		rows[i].style.backgroundColor = "antiquewhite";
		// 		}
		// 		else if (relation_field === "Gaurdian") {
		// 		rows[i].style.backgroundColor = "grey";
		// 		}
		// 		else if (relation_field === "Siblings") {
		// 		rows[i].style.backgroundColor = "olive";
		// 		}
		// 	}
		// 	}

	},
	
	refresh(frm){
		// cur_frm.fields_dict.present.grid.grid_pagination.page_length = 5
        // cur_frm.refresh_fields('present')
		// console.log("refresh")
        // set_css(frm);   		
				
		frappe.call({			
			method:"grid_refresh",
			doc:frm.doc,
			callback:function(r){
				if (r.message){        					
					frm.refresh_fields("today_late")            
					frm.refresh_fields("in_office")
					frm.refresh_fields("out_office")
					frm.refresh_fields("present")
					frm.refresh_fields("absent")
					frm.refresh_fields("details")
				}				
			},

		
		})

		frm.fields_dict['present'].grid.wrapper.css({
            'max-height': '230px', 
            'overflow-y': 'auto'
        });

		frm.fields_dict['absent'].grid.wrapper.css({
            'max-height': '230px',
            'overflow-y': 'auto'
        });

		frm.fields_dict['in_office'].grid.wrapper.css({
            'max-height': '230px',
            'overflow-y': 'auto'
        });

		frm.fields_dict['out_office'].grid.wrapper.css({			
            'max-height': '230px',
            'overflow-y': 'auto'
        });

		frm.fields_dict['today_late'].grid.wrapper.css({			
            'max-height': '230px',
            'overflow-y': 'auto'			
        });

		frm.fields_dict['ref_img'].$wrapper.find('.control-input-wrapper').css({
            'height': '100px',
            'width': '100px'
        });	

		
	

	},

		
});


function get_time()
{

	var currentTime = new Date()
	var hours = currentTime.getHours();
	var minutes = currentTime.getMinutes();

	var formattedHours = hours < 10 ? '0' + hours : hours;
	var formattedMinutes = minutes < 10 ? '0' + minutes : minutes;

	var formattedTime = formattedHours + ':' + formattedMinutes

	return formattedTime;
	  
}
