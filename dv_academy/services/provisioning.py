
import frappe
from frappe import _
import re



def provision_student(full_name, email, phone, password):
    """Create Customer, Contact and Website User."""

    # 1. Create Customer
    customer = frappe.new_doc("Customer")
    customer.customer_name = full_name
    customer.customer_type = "Individual"
    customer.customer_group = "Individual"
    customer.territory = "Egypt"
    customer.email_id = email
    customer.mobile_no = phone

    customer.insert(ignore_permissions=True)

    # 2. Create or update Contact
    contact = get_or_create_contact(
        full_name=full_name,
        email=email,
        phone=phone,
        customer=customer
    )

    # 3. Create Website User
    user = frappe.new_doc("User")
    user.email = email
    user.first_name = full_name
    user.mobile_no = phone
    user.user_type = "Website User"
    user.enabled = 1
    user.send_welcome_email = 0
    user.new_password = password

    user.append("roles", {
        "role": "Customer"
    })

    user.insert(ignore_permissions=True)

    # 4. Link Contact to User
    contact = frappe.get_doc("Contact", contact.name)
    contact.user = user.name
    contact.save(ignore_permissions=True)

    # 5. Link User to Customer
    customer.append("portal_users", {
        "user": user.name
    })

    customer.save(ignore_permissions=True)

    return {
        "customer": customer.name,
        "user": user.name
    }


def get_or_create_contact(full_name, email, phone, customer):
    """Find an existing Contact or create a new one."""

    contact_name = frappe.db.get_value(
        "Contact Email",
        {"email_id": email},
        "parent"
    )

    if contact_name:
        contact = frappe.get_doc("Contact", contact_name)

    else:
        contact = frappe.new_doc("Contact")
        contact.first_name = full_name

        contact.append("email_ids", {
            "email_id": email,
            "is_primary": 1
        })

    # Add phone if not already present
    if phone:
        phone_exists = any(
            row.phone == phone
            for row in contact.phone_nos
        )

        if not phone_exists:
            contact.append("phone_nos", {
                "phone": phone,
                "is_primary_phone": 1
            })

    # Link Contact to Customer if not already linked
    linked = any(
        row.link_doctype == "Customer"
        and row.link_name == customer.name
        for row in contact.links
    )

    if not linked:
        contact.append("links", {
            "link_doctype": "Customer",
            "link_name": customer.name
        })

    if contact.is_new():
        contact.insert(ignore_permissions=True)
    else:
        contact.save(ignore_permissions=True)

    return contact
