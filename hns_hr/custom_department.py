import frappe
from frappe.model.document import Document
    
def before_save(self,method):
    if self.custom_copyto_all_company:       
        data = frappe.get_all('Company',fields=['name'])                
        for i in data:        
            if i.name != self.company: 
                doc=frappe.new_doc("Department")
                doc.department_name=self.department_name
                doc.company=i.name
                doc.parent_department=self.parent_department
                doc.save()
