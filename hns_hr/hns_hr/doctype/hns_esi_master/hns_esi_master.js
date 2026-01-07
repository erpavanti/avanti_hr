// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns ESI Master", {
	// refresh :function(frm) {
    //     frm.set_query('account','items', function(frm,cdt,cdn) {
    //         let row = locals[cdt][cdn];
    //         //console.log("line 11",row.company);
    //         return {
    //             filters : {
    //                 company : row.company,
    //                 is_group : 0
    //             }
    //         };
    //     });
    // },
    earning_salary: function(frm){
	    if(frm.doc.earning_salary === 1){
	        frm.set_value('basic_salary', 0);
	    }
        else{
            frm.set_value('basic_salary', 1);
        }
	},
	basic_salary: function(frm){
		if(frm.doc.basic_salary === 1){
	        frm.set_value('earning_salary', 0);
	    }
        else{
            frm.set_value('earning_salary', 1);
        }
	}
});
