// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Time Office Parameter', {

	from_time:function(frm){
		if (frm.doc.to_time)
		{
			if (frm.doc.from_time>frm.doc.to_time)			
			{
				frappe.throw("From time Should be Less than To Time")
			}
		}
		
		if(frm.doc.from_time&& frm.doc.to_time)
		{
		const differenceInMinutes = getTimeDifferenceInMinutes(frm.doc.from_time,frm.doc.to_time);
		frm.doc.total_time=Math.round(differenceInMinutes,2)
		frm.refresh_field("total_time")
		}
	},

	to_time:function(frm){
		if (frm.doc.to_time<frm.doc.from_time)			
			{
				frappe.throw("To time Should be Greater than From Time")
			}

		if(frm.doc.from_time && frm.doc.to_time)
		{
		console.log("to_time",frm.doc.to_time)
		const differenceInMinutes = getTimeDifferenceInMinutes(frm.doc.from_time,frm.doc.to_time);
		frm.doc.total_time=Math.round(differenceInMinutes,2)
		frm.refresh_field("total_time")
		}
	},
});

function getTimeDifferenceInMinutes(time1, time2) {
	const date1 = new Date(`1970-01-01T${time1}`);
	const date2 = new Date(`1970-01-01T${time2}`);
	const timeDifferenceMs = date2 - date1;
	const timeDifferenceMinutes = timeDifferenceMs / (1000 * 60);
	return Math.abs(timeDifferenceMinutes); // Use Math.abs to ensure a positive result
  }