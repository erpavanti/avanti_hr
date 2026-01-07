from hns_hr.setup.add_field import add_new_field

def after_migrate():
    add_new_field()