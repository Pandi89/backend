def serialize_employee(emp):
    return {
        "id": emp.id,
        "employee_code": emp.employee_code,
        "first_name": emp.first_name,
        "last_name": emp.last_name,
        "email": emp.email,
        "phone_number": emp.phone_number,
        "aadhar_number": emp.aadhar_number,
        "is_active": emp.is_active,
        "date_of_joining": str(emp.date_of_joining) if emp.date_of_joining else None
    }


def serialize_user(user):
    if isinstance(user, dict):
        return user  # already serialized

    return {
        "id": user.id,
        "employee_id": user.employee_id,
        "email": user.email,
        "role_id": user.role_id,
        "is_active": user.is_active,
        "last_login_at": user.last_login_at,
        "created_at": user.created_at
    }


def serialize(obj):
    return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}


def serialize_employee_record(record):

    emp = record[0]
    department_name = record[1]
    designation_name = record[2]
    business_unit_name = record[3]
    manager_first_name = record[4]
    manager_last_name = record[5]
    base_location_name = record[6]

    return {
        "id": emp.id,
        "employee_code": emp.employee_code,
        "first_name": emp.first_name,
        "last_name": emp.last_name,
        "gender": emp.gender,
        "date_of_birth": emp.date_of_birth,
        "blood_group": emp.blood_group,

        "email": emp.email,
        "phone_number": emp.phone_number,
        "emergency_contact": emp.emergency_contact,
        "emergency_contact_number": emp.emergency_contact_number,

        # WITH NAMES
        "department_id": emp.department_id,
        "department_name": department_name,

        "designation_id": emp.designation_id,
        "designation_name": designation_name,

        "business_unit_id": emp.business_unit_id,
        "business_unit_name": business_unit_name,

        # MANAGER NAME
        "manager_id": emp.manager_id,
        "manager_name": (
            f"{manager_first_name} {manager_last_name}"
            if manager_first_name else None
        ),

        "employment_type": emp.employment_type,
        "employment_status": emp.employment_status,

        "date_of_joining": emp.date_of_joining,
        "date_of_exit": emp.date_of_exit,

        "pan_number": emp.pan_number,
        "aadhar_number": emp.aadhar_number,

        "address_line1": emp.address_line1,
        "address_line2": emp.address_line2,
        "city": emp.city,
        "state": emp.state,
        "country": emp.country,
        "postal_code": emp.postal_code,

        "is_active": emp.is_active,
        "is_timesheet": emp.is_timesheet,
        "base_location_id": emp.base_location_id,
        "base_location_name": base_location_name,

        "created_by": emp.created_by,
        "updated_by": emp.updated_by,
        "created_at": emp.created_at,
        "updated_at": emp.updated_at
    }

def serialize(obj):
    if isinstance(obj, list):
        return [
            {c.name: getattr(item, c.name) for c in item.__table__.columns}
            for item in obj
        ]
    else:
        return {
            c.name: getattr(obj, c.name)
            for c in obj.__table__.columns
        }