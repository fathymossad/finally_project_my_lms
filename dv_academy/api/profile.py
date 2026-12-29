
import frappe
from frappe import _

#تحدد الـ Customer المرتبط بالمستخدم الحالي
def get_student():
    user = frappe.session.user

    if user == "Guest":
        frappe.throw(_("Please log in."), frappe.PermissionError)

    customers = frappe.get_all(
        "Portal User",
        filters={
            "parenttype": "Customer",
            "user": user,
        },
        pluck="parent",
    )

    if len(customers) != 1:
        frappe.throw(
            _("No active student account."),
            frappe.PermissionError,
        )

    return customers[0]


#تجيب Contact الخاص بالطالب
def get_student_contact(customer):
    contacts = frappe.get_all(
        "Dynamic Link",
        filters={
            "link_doctype": "Customer",
            "link_name": customer,
            "parenttype": "Contact",
        },
        pluck="parent",
    )

    for contact_name in contacts:
        contact = frappe.get_doc("Contact", contact_name)

        if contact.user == frappe.session.user:
            return contact

    frappe.throw(_("Student contact was not found."))


#تجيب Address الخاص بالطالب
def get_student_address(customer):
    addresses = frappe.get_all(
        "Dynamic Link",
        filters={
            "link_doctype": "Customer",
            "link_name": customer,
            "parenttype": "Address",
        },
        pluck="parent",
    )

    if not addresses:
        return None

    return frappe.get_doc("Address", addresses[0])


#ترجع بيانات البروفايل للطالب الحالي
@frappe.whitelist()
def get_profile():
    customer = get_student()
    contact = get_student_contact(customer)
    address = get_student_address(customer)

    user = frappe.get_doc("User", frappe.session.user)

    mobile = ""
    for phone in contact.phone_nos:
        if phone.is_primary_mobile_no or not mobile:
            mobile = phone.phone

        if phone.is_primary_mobile_no:
            break

    return {
        "full_name": user.full_name,
        "email": user.email,
        "user_image": user.user_image,
        "mobile": mobile or user.mobile_no or "",
        "city": address.city if address else "",
    }


#تحديث بيانات البروفايل للطالب الحالي
@frappe.whitelist()
def update_profile(mobile, city, full_name, email):
    customer = get_student()
    contact = get_student_contact(customer)
    address = get_student_address(customer)

    mobile = (mobile or "").strip()
    city = (city or "").strip()
    full_name = (full_name or "").strip()
    email = (email or "").strip().lower()

    if not mobile:
        frappe.throw(_("Mobile number is required."))

    if not city:
        frappe.throw(_("City is required."))

    # Update the primary mobile number on Contact
    primary_phone = None

    for phone in contact.phone_nos:
        if phone.is_primary_mobile_no:
            primary_phone = phone
            break

    if primary_phone:
        primary_phone.phone = mobile
    else:
        contact.append("phone_nos", {
            "phone": mobile,
            "is_primary_phone": 1,
            "is_primary_mobile_no": 1,
        })

    contact.save(ignore_permissions=True)

    # Update the student's own Address
    if address:
        address.city = city
        address.save(ignore_permissions=True)
    else:
        address = frappe.get_doc({
            "doctype": "Address",
            "address_title": contact.first_name or frappe.session.user,
            "address_type": "Personal",
            "address_line1": city,
            "city": city,
            "country": "Egypt",
            "links": [{
                "link_doctype": "Customer",
                "link_name": customer,
            }],
        })
        address.insert(ignore_permissions=True)

    return {
        "success": True,
        "message": _("Profile updated successfully."),
    }
