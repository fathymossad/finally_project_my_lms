
import frappe
import hashlib
import hmac
from frappe import _
import re

from frappe.utils import validate_email_address


from dv_academy.services.provisioning import provision_student


#جلب كل الكورسات المتاحة للعرض في الموقع
@frappe.whitelist(allow_guest=True)
def get_courses():
    courses = frappe.get_all(
        "Item",
        filters={"disabled": 0, "is_sales_item": 1},
        fields=["item_code", "item_name", "item_group", "description"],
        order_by="item_name asc",
    )

    for course in courses:
        price = frappe.db.get_value(
            "Item Price",
            {
                "item_code": course.item_code,
                "price_list": "Standard Selling"
            },
            ["price_list_rate", "currency"],
            as_dict=True,
        )

        course.price = price.price_list_rate if price else 0
        course.currency = price.currency if price else "EGP"
        course.is_free = course.price == 0

    return courses


#جلب تفاصيل كورس واحد باستخدام كوده
@frappe.whitelist(allow_guest=True)
def get_course(item_code):
    course = frappe.get_value(
        "Item",
        {
            "item_code": item_code,
            "disabled": 0,
            "is_sales_item": 1
        },
        ["item_code", "item_name", "item_group", "description"],
        as_dict=True,
    )

    if not course:
        frappe.throw(_("Course not found."))

    price = frappe.db.get_value(
        "Item Price",
        {
            "item_code": course.item_code,
            "price_list": "Standard Selling"
        },
        ["price_list_rate", "currency"],
        as_dict=True,
    )

    course.price = price.price_list_rate if price else 0
    course.currency = price.currency if price else "EGP"
    course.is_free = course.price == 0

    return course



# جلب الـ Events المفتوحة والمتاحة لكورس معين
@frappe.whitelist(allow_guest=True)
def get_course_batches(item_code):

    # التأكد إن الكورس موجود
    if not frappe.db.exists(
        "Item",
        {
            "item_code": item_code,
            "disabled": 0,
            "is_sales_item": 1,
        },
    ):
        frappe.throw(_("Course not found."))

    # جلب الـ Events المرتبطة بالكورس
    course_events = frappe.get_all(
        "Event Participants",
        filters={
            "reference_doctype": "Item",
            "reference_docname": item_code,
        },
        fields=["parent"],
    )

    event_names = list(set(row.parent for row in course_events))

    if not event_names:
        return []

    # جلب الـ Events المفتوحة
    events = frappe.get_all(
        "Event",
        filters={
            "name": ["in", event_names],
            "status": "Open",
        },
        fields=["name"],
    )

    seats = int(frappe.conf.get("batch_seats") or 30)

    available_events = []

    for event in events:

        enrolled_count = frappe.db.count(
            "Event Participants",
            filters={
                "parent": event.name,
                "reference_doctype": "Sales Order",
            },
        )

        available_seats = seats - enrolled_count

        if available_seats > 0:
            available_events.append({
                "name": event.name,
                "enrolled_count": enrolled_count,
                "available_seats": available_seats,
            })

    return available_events



# جلب دروس الكورس لعرضها في صفحة تفاصيل الكورس
@frappe.whitelist(allow_guest=True)
def get_course_lessons(item_code):
    course_exists = frappe.db.exists(
        "Item",
        {
            "item_code": item_code,
            "disabled": 0,
            "is_sales_item": 1,
        },
    )

    if not course_exists:
        frappe.throw(_("Course not found."))

    lessons = frappe.get_all(
        "Help Article",
        filters={
            "category": item_code,
            "title": ["not like", "Quiz ·%"],
        },
        fields=[
            "name",
            "title",
            "content",
            "level",
        ],
        order_by="title asc",
        limit_page_length=0,
    )

    for lesson in lessons:
        lesson.content = frappe.utils.strip_html(
            lesson.content or ""
        )
        lesson.content = " ".join(lesson.content.split())

        if len(lesson.content) > 140:
            lesson.content = lesson.content[:140].rsplit(" ", 1)[0] + "..."

    return lessons



# تسجيل طالب جديد
@frappe.whitelist(allow_guest=True)
def register_student(full_name, email, password, phone=None):

    # 1. Clean input
    full_name = (full_name or "").strip()
    email = (email or "").strip().lower()
    phone = (phone or "").strip()

    # 2. Validate input
    if not full_name:
        frappe.throw(_("Full name is required."))

    if not email:
        frappe.throw(_("Email is required."))

    validate_email_address(email, throw=True)

    if not password or len(password) < 8:
        frappe.throw(_("Password must be at least 8 characters."))

    # 3. Check existing records
    if frappe.db.exists("User", email):
        frappe.throw(_("An account with this email already exists."))

    if frappe.db.exists("Customer", {"email_id": email}):
        frappe.throw(_("A customer with this email already exists."))

    # 4. Create student records
    result = provision_student(
        full_name=full_name,
        email=email,
        phone=phone,
        password=password
    )

    return {
        "success": True,
        "message": _("Your account has been created. You can now log in."),
        "customer": result["customer"],
        "email": result["user"]
    }



#التحقق من صحة كود الشهادة
def certificate_code(sales_order_name):
    secret_key = frappe.local.conf.secret_key

    signature = hmac.new(
        secret_key.encode(),
        sales_order_name.encode(),
        hashlib.sha256,
    ).hexdigest()[:10]

    return f"{sales_order_name}.{signature}"


#التحقق من صحة كود شهادة الطالب
@frappe.whitelist(allow_guest=True)
def verify_certificate(code):
    sales_order_name, separator, signature = code.rpartition(".")

    if not separator or not sales_order_name:
        return {"valid": False}

    expected_code = certificate_code(sales_order_name)

    if not hmac.compare_digest(expected_code, code):
        return {"valid": False}

    order = frappe.db.get_value(
        "Sales Order",
        sales_order_name,
        ["status", "customer_name", "modified", "docstatus"],
        as_dict=True,
    )

    if not order or order.status != "Closed" or order.docstatus != 1:
        return {"valid": False}

    items = frappe.get_all(
        "Sales Order Item",
        filters={"parent": sales_order_name},
        fields=["item_name"],
        limit=1,
    )

    if not items:
        return {"valid": False}

    return {
        "valid": True,
        "student_name": order.customer_name,
        "course_title": items[0].item_name,
        "issue_date": order.modified.date(),
    }
