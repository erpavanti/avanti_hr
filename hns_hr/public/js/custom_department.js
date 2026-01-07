frappe.ui.form.on('Department', {
    refresh: function(frm) {
        //console.log(frappe.datetime.month_start())
        // console.log(currentMonthFirstDate)
        //console.log("Refresh event")
        if(!frm.doc.__islocal)   
        {
           // console.log("islocal",frm.doc.__islocal)
            frm.set_df_property("custom_copyto_all_company", "read_only", 1)
        }
        //frm.set_df_property("custom_copyto_all_company", "read_only", frm.is_new() ? 0 : 1)
        
    }
}); 