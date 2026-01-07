frappe.ui.form.on('Employee', {
    refresh(frm) {
	    if(!frm.is_new()){
	        frappe.db.get_value("Biometric Master",{ biometric_name: 'hikvision', disabled: 0 },['disabled','biometric_name']).then(biometric_doc => {
                // console.log("line 5",biometric_doc)
	            if (biometric_doc && biometric_doc.message && biometric_doc.message.biometric_name=="hikvision" && biometric_doc.message.disabled === 0) {
            		frm.add_custom_button(__("Push Employee"), function () {
            		    if(!frm.doc.attendance_device_id){
                            frappe.throw(__('Please fill in the Attendance Device ID (Biometric/RF tag ID) field. It is mandatory.'));
                        }
                		frappe.call({
                			method: "hns_hr.hns_hr.doctype.biometric_master.hikvision.add_employee",
                    	    args: {
                                empid : frm.doc.attendance_device_id,
                                emp_name : frm.doc.employee_name,
                                date_of_joining : frm.doc.date_of_joining,
                                gender: frm.doc.gender
                            },
                			callback: function (r) {
                                // console.log("line 19",r.message)
                			  if(r.message){
                			        let data = r.message
                			        frappe.msgprint({
                                        title: __('Employee Data'),
                                        message: __(data),
                                        indicator: 'green'
                                    });
                			    }
                			}
                		});
                	}, "Create");
        	
            		frm.add_custom_button(__("Push Face Data"), function () {
            		    if(!frm.doc.image){
                            frappe.throw(__('Please Upload in the Image field. It is mandatory.'));
                        }
            		    if(!frm.doc.attendance_device_id){
                            frappe.throw(__('Please fill in the Attendance Device ID (Biometric/RF tag ID) field. It is mandatory.'));
                        }
                		frappe.call({
                			method: "hns_hr.hns_hr.doctype.biometric_master.hikvision.add_faceimage",
                			 args: {
                                empid : frm.doc.attendance_device_id,
                                faceurl : encodeURI(frm.doc.image)
                            },
                			callback: function (r) {
                			    if(r.message){
                			        let data = r.message
                			        frappe.msgprint({
                                        title: __('Face Data'),
                                        message: __(data),
                                        indicator: 'green'
                                    });
                			    }
                			}
                		});
                	}, "Create");
	            }
            });
        }
        let flag = frappe.boot["Doctype~Hns Manual Payroll~Earning Deduction Base On Salary Structure"].toLowerCase();
        console.log("Final Flag:", flag);
        if (flag == 'true') {
            // console.log("line 115");
            frm.set_df_property("custom_pf_basic", "hidden", 1);
            frm.set_df_property("custom_esi_number", "hidden", 1);
        }
        else{
            frm.set_df_property("custom_pf_basic", "hidden", 0);
            frm.set_df_property("custom_esi_number", "hidden", 0);
        }
	},
    employment_type: function(frm) {
        if(frm.doc.employment_type == "Probation")
        {
            var cur_date = new Date();
            let confirmation_days= 0
            let notice_no_days= 0
            let para_confirmation_days = frappe.boot['Doctype~Employee~Confirmation_date_days']
            let para_notice_no_days = frappe.boot['Doctype~Employee~Notice_no_of_days']
            if(para_confirmation_days){
                confirmation_days = para_confirmation_days
            }
            if(para_notice_no_days){
                notice_no_days = para_notice_no_days
            }
            if(frm.doc.date_of_joining){
                cur_date = frm.doc.date_of_joining
            }
            let f_confirmation_date = addDaysToDate(cur_date, confirmation_days);
        	frm.set_value("final_confirmation_date", f_confirmation_date);
        	frm.set_value("notice_number_of_days", notice_no_days);
        }
	},
    validate: function(frm) {
        var dob = frm.doc.date_of_birth;
        var currentDate = frappe.datetime.now_date();

        var dobDate = moment(dob, "YYYY-MM-DD").toDate();  
        var currentDateObj = moment(currentDate, "YYYY-MM-DD").toDate();  
        
        var age = calculateYearDiff(dobDate, currentDateObj);
        console.log(age);
        if (age <= 18)
        {
            
            frappe.msgprint("Age Must Be Greater Than 18 Years");
            
            
        } 
    }, 
    marital_status:function(frm){
        var marital_status = frm.doc.marital_status;
        if(marital_status == "Married")
        {
            frm.toggle_display("wedding_anniversary_date",true);
        }
    }
   
});

function calculateYearDiff(date1, date2) {
    var yearDiff = date2.getFullYear() - date1.getFullYear();

    if (date2.getMonth() < date1.getMonth() ||
        (date2.getMonth() === date1.getMonth() && date2.getDate() < date1.getDate())) {
        yearDiff--;
    }

    return yearDiff;
}

function addDaysToDate(cur_date, days) {
    let date = new Date(cur_date);
    date.setDate(date.getDate() + parseInt(days));
  
    let yyyy = date.getFullYear();
    let mm = String(date.getMonth() + 1).padStart(2, '0');
    let dd = String(date.getDate()).padStart(2, '0');
  
    return yyyy + '-' + mm + '-' + dd;
}