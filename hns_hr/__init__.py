__version__ = '07.01.1'

try:
    from hns_hr.monkey_patches.monkey_patches import apply_monkey_patches        

    # Apply once
    if not getattr(apply_monkey_patches, "_patched_by_hns", False):
        apply_monkey_patches()
        apply_monkey_patches._patched_by_hns = True

except Exception as e:
    # Frappe not initialized yet? ignore silently during setup.py install
    pass

# import os
# import importlib
# import frappe

# app_name = "hns_hr"
# patches_loaded = False

# def load_monkey_patches():
#     global patches_loaded

#     if patches_loaded or app_name not in frappe.get_installed_apps():
#         return

#     patches_loaded = True
    
#     for module_name in os.listdir(frappe.get_app_path(app_name, "monkey_patches")):
#         if not module_name.endswith(".py") or module_name == "__init__.py":
#             continue
                
#         importlib.import_module(f"{app_name}.monkey_patches." + module_name[:-3])


# old_get_hooks = frappe.get_hooks


# def get_hooks(*args, **kwargs):
#     load_monkey_patches()
#     return old_get_hooks(*args, **kwargs)


# frappe.get_hooks = get_hooks

# old_connect = frappe.connect


# def connect(*args, **kwargs):
#     old_connect(*args, **kwargs)
#     load_monkey_patches()


# frappe.connect = connect