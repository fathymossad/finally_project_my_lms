import frappe
from frappe.utils import add_days, today

# DV Academy demo data for Frappe/ERPNext v15.
# Course=Item, Category=Item Group, Lesson=Help Article,
# Enrollment=Sales Order, Payment=Sales Invoice/Payment Entry, Progress=ToDo.
# Run: bench --site academy execute dv_academy.demo_data.run
# Create-only: safe to rerun. Automatic deletion is intentionally disabled.

PASSWORD = "Demo@12345"
DOMAIN = "@demo.dv"
INSTRUCTOR = f"instructor{DOMAIN}"

COURSES = [
    {"code": "VUE-101", "title": "Vue 3 Fundamentals", "group": "Front-End", "fee": 1500,
     "lessons": [
         ("01 - Welcome to Vue", "<h2>Welcome to Vue</h2><p>Introduction to Vue 3.</p>", 1),
         ("02 - Reactivity", "<h2>Reactivity</h2><p>Learn ref() and reactive().</p>", 0),
         ("03 - Components and Props", "<h2>Components and Props</h2><p>Build reusable components.</p>", 0),
         ("04 - Router", "<h2>Vue Router</h2><p>Navigate between pages.</p>", 0)],
     "quiz": (
         "Quiz · 02 Reactivity",
         """## Which function makes a primitive value reactive?
- [ ] reactive()
- [x] ref()
- [ ] computed()
- [ ] watch()

## What does v-model do on a component?
- [ ] Registers a global component
- [x] Binds a prop and listens for its update event
- [ ] Creates a Pinia store
- [ ] Imports a composable
"""
     )},
    {"code": "HTML-101", "title": "HTML and CSS Basics", "group": "Front-End", "fee": 0,
     "lessons": [
         ("01 - Semantic HTML", "<h2>Semantic HTML</h2><p>Use header, main, nav and footer.</p>", 1),
         ("02 - HTML Forms", "<h2>HTML Forms</h2><p>Learn labels and inputs.</p>", 0),
         ("03 - Flexbox", "<h2>Flexbox</h2><p>Build layouts with Flexbox.</p>", 0)],
     "quiz": (
         "Quiz · 01 Semantic HTML",
         """## Which tag is used for the main navigation?
- [ ] div
- [x] nav
- [ ] section
- [ ] span
"""
     )},
    {"code": "SQL-101", "title": "SQL for Beginners", "group": "Data", "fee": 0,
     "lessons": [
         ("01 - SELECT", "<h2>SELECT</h2><p>Read data from database tables.</p>", 1),
         ("02 - JOIN", "<h2>JOIN</h2><p>Combine related table data.</p>", 0)],
     "quiz":None
#          "Quiz · 03 Flexbox",
#          """## What is the default value of the flex-direction property?
# - [ ] row
# - [x] row
# - [ ] column
# - [ ] column-reverse
# """
    }
]

STUDENTS = [
    ("Sara Ahmed", "sara", "01001234567", "Cairo"),
    ("Omar Hassan", "omar", "01112345678", "Alexandria"),
    ("Mona Khaled", "mona", "01223456789", "Giza"),
    ("Ali Mostafa", "ali", "01512345670", "Mansoura"),
]


def log(message):
    print(message)


def get_config():
    company = frappe.defaults.get_global_default("company")
    price_list = (frappe.db.get_single_value("Selling Settings", "selling_price_list")
                  or frappe.db.get_value("Price List", {"selling": 1, "enabled": 1}, "name"))
    if not company:
        frappe.throw("Set a default Company before running the demo script.")
    if not price_list:
        frappe.throw("Set a selling Price List in Selling Settings.")
    currency = (frappe.db.get_value("Price List", price_list, "currency")
                or frappe.db.get_value("Company", company, "default_currency"))
    customer_group = "Individual" if frappe.db.exists("Customer Group", "Individual") else "All Customer Groups"
    territory = "Egypt" if frappe.db.exists("Territory", "Egypt") else "All Territories"
    return frappe._dict(company=company, price_list=price_list, currency=currency,
                        customer_group=customer_group, territory=territory)


def ensure_item_group(name, parent):
    if frappe.db.exists("Item Group", name):
        return
    frappe.get_doc({"doctype": "Item Group", "item_group_name": name,
                    "parent_item_group": parent, "is_group": 1}).insert(ignore_permissions=True)
    log(f"Created Item Group: {name}")


def ensure_user(email, first, last, user_type, role, mobile=None):
    if frappe.db.exists("User", email):
        return
    values = {"doctype": "User", "email": email, "first_name": first, "last_name": last,
              "user_type": user_type, "send_welcome_email": 0,
              "new_password": PASSWORD, "roles": [{"role": role}]}
    if mobile:
        values["mobile_no"] = mobile
    doc = frappe.get_doc(values)
    doc.flags.ignore_password_policy = True
    doc.insert(ignore_permissions=True)
    log(f"Created User: {email}")


def create_catalog(conf):
    ensure_item_group("Courses", "All Item Groups")
    for group in ("Front-End", "Data"):
        ensure_item_group(group, "Courses")

    for course in COURSES:
        code = course["code"]
        if not frappe.db.exists("Item", code):
            frappe.get_doc({
                "doctype": "Item", "item_code": code, "item_name": course["title"],
                "item_group": course["group"], "stock_uom": "Nos",
                "is_stock_item": 0, "is_sales_item": 1, "is_purchase_item": 0,
                "description": f"DV Academy course: {course['title']}",
            }).insert(ignore_permissions=True)
            log(f"Created Course Item: {code}")

        if course["fee"] > 0 and not frappe.db.exists(
            "Item Price", {"item_code": code, "price_list": conf.price_list, "selling": 1}
        ):
            frappe.get_doc({
                "doctype": "Item Price", "item_code": code, "uom": "Nos",
                "price_list": conf.price_list, "price_list_rate": course["fee"],
                "currency": conf.currency, "selling": 1, "buying": 0,
            }).insert(ignore_permissions=True)
            log(f"Created Item Price: {code}")


def create_lessons():
    ensure_user(INSTRUCTOR, "Demo", "Instructor", "System User", "Knowledge Base Contributor")
    for course in COURSES:
        code = course["code"]
        if not frappe.db.exists("Help Category", code):
            category = frappe.get_doc({
                "doctype": "Help Category", "category_name": code, "published": 1
            })
            category.name = code
            category.insert(ignore_permissions=True)
            log(f"Created Help Category: {code}")

        for title, content, published in course["lessons"]:
            filters = {"title": title, "category": code}
            if not frappe.db.exists("Help Article", filters):
                frappe.get_doc({
                    "doctype": "Help Article", "title": title, "category": code,
                    "content": content, "published": published,
                    "author": INSTRUCTOR, "level": "Beginner",
                }).insert(ignore_permissions=True)
                log(f"Created Lesson: {title}")

        if course.get("quiz"):
            quiz_title, quiz_content = course["quiz"]

            filters = {
                "title": quiz_title,
                "category": code,
            }

            if not frappe.db.exists("Help Article", filters):
                frappe.get_doc({
                    "doctype": "Help Article",
                    "title": quiz_title,
                    "category": code,
                    "content": quiz_content,
                    "published": 0,
                    "author": INSTRUCTOR,
                    "level": "Beginner",
                }).insert(ignore_permissions=True)

                log(f"Created Quiz: {quiz_title}")

def create_batches():
    for name, start, end in [("Batch A", 7, 37), ("Batch B", 21, 51)]:
        subject = f"VUE-101 - {name}"
        if frappe.db.exists("Event", {"subject": subject}):
            continue
        event = frappe.get_doc({
            "doctype": "Event", "subject": subject, "event_type": "Public", "status": "Open",
            "starts_on": f"{add_days(today(), start)} 10:00:00",
            "ends_on": f"{add_days(today(), end)} 12:00:00",
            "description": "DV Academy demo batch for Vue 3 Fundamentals.",
        })
        event.append("event_participants", {
            "reference_doctype": "Item", "reference_docname": "VUE-101"
        })
        event.insert(ignore_permissions=True)
        log(f"Created Batch: {subject}")


def create_student(full_name, slug, mobile, city, conf):
    email = f"{slug}{DOMAIN}"
    first, _, last = full_name.partition(" ")
    existing_customer = frappe.db.get_value("Customer", {"customer_name": full_name}, "name")
    if existing_customer:
        return existing_customer
    if frappe.db.exists("User", email):
        frappe.throw(f"{email} already exists without the expected demo Customer. Review it manually.")

    ensure_user(email, first, last, "Website User", "Customer", mobile)
    customer = frappe.get_doc({
        "doctype": "Customer", "customer_name": full_name, "customer_type": "Individual",
        "customer_group": conf.customer_group, "territory": conf.territory,
    })
    customer.append("portal_users", {"user": email})
    customer.insert(ignore_permissions=True)

    contact = frappe.get_doc({"doctype": "Contact", "first_name": first, "last_name": last, "user": email})
    contact.add_email(email, is_primary=True)
    contact.add_phone(mobile, is_primary_mobile_no=True)
    contact.append("links", {"link_doctype": "Customer", "link_name": customer.name})
    contact.insert(ignore_permissions=True)

    address = frappe.get_doc({
        "doctype": "Address", "address_title": full_name, "address_type": "Personal",
        "address_line1": city, "city": city, "country": "Egypt",
    })
    address.append("links", {"link_doctype": "Customer", "link_name": customer.name})
    address.insert(ignore_permissions=True)
    log(f"Created Student: {full_name} ({email})")
    return customer.name


def create_enrollment(customer, course_code, conf, batch=None):
    existing = frappe.db.sql("""
        SELECT so.name FROM `tabSales Order` so
        JOIN `tabSales Order Item` soi ON soi.parent = so.name
        WHERE so.customer = %s AND soi.item_code = %s AND so.docstatus < 2
        LIMIT 1
    """, (customer, course_code), as_dict=True)
    if existing:
        invoice = frappe.db.get_value("Sales Invoice Item",
                                      {"sales_order": existing[0].name}, "parent")
        return existing[0].name, invoice

    order = frappe.get_doc({
        "doctype": "Sales Order", "customer": customer, "company": conf.company,
        "transaction_date": today(), "delivery_date": today(),
        "selling_price_list": conf.price_list,
        "items": [{"item_code": course_code, "qty": 1, "delivery_date": today()}],
    })
    order.flags.ignore_permissions = True
    order.insert()
    order.submit()

    if batch:
        event = frappe.get_doc("Event", batch)
        event.append("event_participants", {
            "reference_doctype": "Sales Order", "reference_docname": order.name
        })
        event.save(ignore_permissions=True)

    invoice_name = None
    if order.grand_total > 0:
        from erpnext.selling.doctype.sales_order.sales_order import make_sales_invoice
        invoice = make_sales_invoice(order.name)
        invoice.flags.ignore_permissions = True
        invoice.insert()
        invoice_name = invoice.name
    log(f"Created Enrollment: {order.name} / {course_code} / invoice={invoice_name}")
    return order.name, invoice_name


def complete_lessons(slug, course_code, count):
    user = f"{slug}{DOMAIN}"
    lessons = frappe.get_all("Help Article",
        filters={"category": course_code, "published": 1},
        fields=["name", "title"], order_by="title asc")
    for lesson in lessons[:count]:
        filters = {"reference_type": "Help Article",
                   "reference_name": lesson.name, "allocated_to": user}
        if not frappe.db.exists("ToDo", filters):
            frappe.get_doc({
                "doctype": "ToDo", **filters, "status": "Closed",
                "description": f"Completed lesson: {lesson.title}",
            }).insert(ignore_permissions=True)


def run():
    log("Starting DV Academy demo data...")
    conf = get_config()
    for doctype, name in [("UOM", "Nos"), ("Item Group", "All Item Groups")]:
        if not frappe.db.exists(doctype, name):
            frappe.throw(f"Required default missing: {doctype} {name}")

    log("1/5 Courses")
    create_catalog(conf)
    log("2/5 Instructor and lessons")
    create_lessons()
    log("3/5 Batches")
    create_batches()
    log("4/5 Students")
    customers = {
        slug: create_student(full, slug, mobile, city, conf)
        for full, slug, mobile, city in STUDENTS
    }
    log("5/5 Enrollments and progress")
    batch_a = frappe.db.get_value("Event", {"subject": "VUE-101 - Batch A"}, "name")
    create_enrollment(customers["sara"], "VUE-101", conf, batch_a)
    complete_lessons("sara", "VUE-101", 1)
    create_enrollment(customers["omar"], "VUE-101", conf, batch_a)
    create_enrollment(customers["mona"], "HTML-101", conf)
    complete_lessons("mona", "HTML-101", 99)
    create_enrollment(customers["ali"], "HTML-101", conf)
    complete_lessons("ali", "HTML-101", 1)

    frappe.db.commit()
    log("Done. Demo accounts: sara/omar/mona/ali@demo.dv and instructor@demo.dv")
    log(f"Password for newly created users: {PASSWORD}")
    log("Paid-course invoices remain Draft; no fake payment was recorded.")


def clear():
    frappe.throw("Automatic deletion is disabled to protect existing site data.")
