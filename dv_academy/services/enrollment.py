
from erpnext.accounts.doctype.payment_entry.payment_entry import (  # pyright: ignore[reportMissingImports]
    get_payment_entry,
)
from erpnext.selling.doctype.sales_order.sales_order import (  # pyright: ignore[reportMissingImports]
    make_sales_invoice,
)

import frappe
from frappe import _
from frappe.utils import today, flt  # pyright: ignore[reportMissingImports]




def course_groups():
    return frappe.conf.get("academy_course_groups") or ["Front-End", "Data"]



def get_company():
    company = frappe.conf.get("academy_company")

    if not company:
        company = frappe.defaults.get_global_default("company")

    if not company:
        frappe.throw(_("Please configure the Academy company."))

    return company



def check_course(course_code):
    if not course_code:
        frappe.throw(_("Course is required."))

    item = frappe.get_cached_doc("Item", course_code)

    if item.disabled or not item.is_sales_item:
        frappe.throw(_("Course is not available."))

    if item.item_group not in course_groups():
        frappe.throw(_("This item is not an Academy course."))

    return item



def get_student_orders(customer):
    return frappe.get_all(
        "Sales Order",
        filters={
            "customer": customer,
            "docstatus": 1,
            "status": ["not in", ["Closed", "Cancelled"]],
        },
        pluck="name",
    )



def check_duplicate_enrollment(customer, course_code):
    student_orders = get_student_orders(customer)

    if not student_orders:
        return

    existing = frappe.db.exists(
        "Sales Order Item",
        {

            "item_code": course_code,
            "parent": ["in", student_orders],
        },
    )

    if existing:
        frappe.throw(
            _("You are already enrolled in this course.")
        )


def reserve_batch(event_name, course_code):
    if not event_name:
        frappe.throw(_("Please select an Event."))

    frappe.db.sql(
        """
        SELECT name
        FROM `tabEvent`
        WHERE name = %s
        FOR UPDATE
        """,
        event_name,
    )

    event = frappe.get_doc("Event", event_name)

    if event.status != "Open":
        frappe.throw(_("This Event is not open for enrollment."))

    has_course = any(
        row.reference_doctype == "Item"
        and row.reference_docname == course_code
        for row in event.event_participants
    )

    if not has_course:
        frappe.throw(_("This Event does not belong to the selected course."))

    seats = frappe.conf.get("batch_seats") or 30

    enrolled_count = sum(
        1
        for row in event.event_participants
        if row.reference_doctype == "Sales Order"
    )

    if enrolled_count >= int(seats):
        frappe.throw(_("This Event is full."))



def add_batch_participant(event_name, sales_order):
    event = frappe.get_doc("Event", event_name)

    event.append(
        "event_participants",
        {
            "reference_doctype": "Sales Order",
            "reference_docname": sales_order,
        },
    )

    event.save(ignore_permissions=True)



def create_submitted_invoice(sales_order):

    invoice = make_sales_invoice(sales_order)

    invoice.flags.ignore_permissions = True
    invoice.insert()
    invoice.submit()

    return invoice.name




def create_demo_payment(invoice_name, payment_amount):
    invoice = frappe.get_doc("Sales Invoice", invoice_name)

    if invoice.docstatus != 1:
        frappe.throw(_("Sales Invoice must be submitted first."))

    outstanding = flt(
        invoice.outstanding_amount,
        invoice.precision("outstanding_amount"),
    )

    if outstanding <= 0:
        frappe.throw(_("This invoice is already paid."))

    if payment_amount is None:
        frappe.throw(_("Payment amount is required."))

    amount = flt(
        payment_amount,
        invoice.precision("outstanding_amount"),
    )

    # The student must pay the complete outstanding amount.
    if amount != outstanding:
        frappe.throw(
            _("The payment amount must equal the full course price: {0}").format(
                frappe.format_value(
                    outstanding,
                    {"fieldtype": "Currency", "options": invoice.currency},
                )
            )
        )

    company = invoice.company

    mode = frappe.get_doc("Mode of Payment", "Cash")

    paid_to = None

    for row in mode.accounts:
        if row.company == company:
            paid_to = row.default_account
            break

    if not paid_to:
        frappe.throw(
            _("Cash account is not configured for company {0}.").format(
                company
            )
        )

    payment = get_payment_entry("Sales Invoice", invoice.name)

    payment.mode_of_payment = "Cash"
    payment.paid_to = paid_to
    payment.paid_amount = amount
    payment.received_amount = amount

    invoice_reference = next(
        (
            row for row in payment.references
            if row.reference_doctype == "Sales Invoice"
            and row.reference_name == invoice.name
        ),
        None,
    )

    if not invoice_reference:
        frappe.throw(_("Payment Entry has no invoice reference."))

    invoice_reference.allocated_amount = amount

    payment.insert(ignore_permissions=True)
    payment.submit()

    invoice.reload()

    remaining = flt(
        invoice.outstanding_amount,
        invoice.precision("outstanding_amount"),
    )

    if remaining > 0:
        frappe.throw(
            _("Payment was created, but the invoice is not fully paid.")
        )

    return payment.name



def enroll(customer, course, batch=None, payment_amount=None):    # Validate everything before elevating privileges
    item = check_course(course)
    check_duplicate_enrollment(customer, course)

    if batch:
        reserve_batch(batch, course)

    company = get_company()

    # Preserve the authenticated student
    original_user = frappe.session.user

    try:
        # Create ERPNext documents using trusted server privileges
        frappe.set_user("Administrator")

        sales_order = frappe.get_doc(
            {
                "doctype": "Sales Order",
                "customer": customer,
                "company": company,
                "transaction_date": today(),
                "delivery_date": today(),
                "items": [
                    {
                        "item_code": item.item_code,
                        "qty": 1,
                    }
                ],
            }
        )

        sales_order.insert()
        sales_order.submit()

        if batch:
            add_batch_participant(batch, sales_order.name)

        invoice_name = None
        payment_entry_name = None

        if sales_order.grand_total > 0:
            invoice_name = create_submitted_invoice(sales_order.name)

            payment_entry_name = create_demo_payment(
                invoice_name,
                payment_amount,
            )

        result = {
            "name": sales_order.name,
            "course": course,
            "course_name": item.item_name,
            "amount": sales_order.grand_total,
            "currency": sales_order.currency,
            "invoice": invoice_name,
            "payment_entry": payment_entry_name,
            "status": "Active" if payment_entry_name else (
                "Active" if sales_order.grand_total == 0 else "Pending Payment"
            ),
            "payment_status": "Paid" if payment_entry_name else (
                "Free" if sales_order.grand_total == 0 else "Pending"
            ),
        }

        return result

    finally:
        # Always restore the original logged-in user
        frappe.set_user(original_user)
