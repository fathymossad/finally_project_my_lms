
import frappe
from frappe import _
from frappe.utils import flt, today

from dv_academy.api.portal import certificate_code

from dv_academy.services.enrollment import enroll as create_enrollment

# from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

from dv_academy.services.progress import (
    get_course_articles,
    get_course_progress,
    mark_article_complete,
)

from dv_academy.services.quiz import (
    get_quiz_data,
    get_quiz_attempts,
    create_quiz_attempt,
)
import json

#تحديد الـ Customer الخاص بالطالب الحالي والتأكد إن حسابه فعال
def get_student():
    user = frappe.session.user

    if user == "Guest":
        frappe.throw(
					_("Please register or login before enrolling in a course."), frappe.PermissionError)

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

    customer = customers[0]

    if frappe.db.get_value("Customer", customer, "disabled"):
        frappe.throw(
            _("Your student account is disabled."),
            frappe.PermissionError,
        )

    return customer


#تحديد هل الطالب أنهى الكورس بالكامل أم ل
def is_course_completed(course, user):
    # Check all lessons
    progress = get_course_progress(course, user)

    lessons_completed = (
        progress["total_lessons"] > 0
        and progress["completed_lessons"] == progress["total_lessons"]
    )

    if not lessons_completed:
        return False

    # Check all quizzes
    _lessons, quizzes = get_course_articles(course)

    for quiz in quizzes:
        attempts = get_quiz_attempts(quiz.name, user)

        quiz_passed = any(
            attempt.status == "Closed"
            for attempt in attempts
        )

        if not quiz_passed:
            return False

    return True


#تجيب كل الكورسات اللي الطالب الحالي عنده فيها Sales Order، وتحسب حالة الاشتراك والدفع والتقدم
@frappe.whitelist()
def get_my_courses():
    customer = get_student()
    user = frappe.session.user

    orders = frappe.get_all(
        "Sales Order",
        filters={
            "customer": customer,
            "docstatus": ["in", [1, 2]],
        },
        fields=[
            "name",
            "transaction_date",
            "grand_total",
            "status",
            "currency",
            "docstatus",
        ],
        order_by="creation desc",
    )

    courses = []

    for order in orders:
        items = frappe.get_all(
            "Sales Order Item",
            filters={"parent": order.name},
            fields=["item_code", "item_name"],
        )

        for item in items:
            course = item.item_code

            # Get course lessons and calculate progress
            progress = get_course_progress(course, user)

            # Get invoice information
            invoice_names = frappe.get_all(
                "Sales Invoice Item",
                filters={
                    "sales_order": order.name,
                    "item_code": course,
                },
                pluck="parent",
            )

            invoice_names = list(set(invoice_names))

            invoices = []

            if invoice_names:
                invoices = frappe.get_all(
                    "Sales Invoice",
                    filters={
                        "name": ["in", invoice_names],
                    },
                    fields=[
                        "name",
                        "docstatus",
                        "outstanding_amount",
                    ],
                )

            # Only submitted invoices count toward payment
            submitted_invoices = [
                invoice
                for invoice in invoices
                if invoice.docstatus == 1
            ]

            outstanding_amount = sum(
                flt(invoice.outstanding_amount)
                for invoice in submitted_invoices
            )

            # Check payment
            is_free = flt(order.grand_total) <= 0

            is_paid = (
                is_free
                or (
                    bool(submitted_invoices)
                    and outstanding_amount <= 0
                )
            )

            # Determine enrollment status
            if order.docstatus == 2:
                enrollment_status = "Cancelled"

            elif not is_paid:
                enrollment_status = "Pending Payment"

            elif is_course_completed(course, user):
                enrollment_status = "Completed"

            else:
                enrollment_status = "Active"

            courses.append({
                "sales_order": order.name,
                "course_code": course,
                "course_name": item.item_name,
                "enrollment_date": order.transaction_date,
                "amount": order.grand_total,
                "currency": order.currency,
                "status": enrollment_status,
                "invoice_names": invoice_names,
                "outstanding_amount": outstanding_amount,
                "total_lessons": progress["total_lessons"],
                "completed_lessons": progress["completed_lessons"],
                "progress_percent": progress["progress_percent"],
            })

    return {
        "customer": customer,
        "total_courses": len(courses),
        "courses": courses,
    }


#مسؤولة عن طلب الاشتراك في كورس
@frappe.whitelist()
def enroll(course, batch=None, payment_amount=None):
    customer = get_student()

    result = create_enrollment(
        customer=customer,
        course=course,
        batch=batch,
        payment_amount=payment_amount,
    )

    return result


#إرجاع شهادات الطالب اللي استوفى شروط إكمال الكورسات
@frappe.whitelist()
def get_my_certificates():
    customer = get_student()
    user = frappe.session.user

    orders = frappe.get_all(
        "Sales Order",
        filters={
            "customer": customer,
            "docstatus": 1,
            "status": "Closed",
        },
        fields=[
            "name",
            "customer_name",
            "transaction_date",
            "modified",
        ],
        order_by="modified desc",
    )

    certificates = []

    for order in orders:
        items = frappe.get_all(
            "Sales Order Item",
            filters={"parent": order.name},
            fields=["item_code", "item_name"],
        )

        if not items:
            continue

        # Get the course linked to this Sales Order
        course = items[0].item_code

        # Check lesson completion
        progress = get_course_progress(course, user)

        lessons_completed = (
            progress["total_lessons"] > 0
            and progress["completed_lessons"] == progress["total_lessons"]
        )

        if not lessons_completed:
            continue

        # Check that every quiz has been passed
        _lessons, quizzes = get_course_articles(course)

        all_quizzes_passed = True

        for quiz in quizzes:
            attempts = get_quiz_attempts(quiz.name, user)

            quiz_passed = any(
                attempt.status == "Closed"
                for attempt in attempts
            )

            if not quiz_passed:
                all_quizzes_passed = False
                break

        if not all_quizzes_passed:
            continue

        # Generate certificate
        code = certificate_code(order.name)

        certificates.append({
            "sales_order": order.name,
            "student_name": order.customer_name,
            "course_code": items[0].item_code,
            "course_name": items[0].item_name,
            "issue_date": order.modified.date(),
            "verification_code": code,
            "verification_url": frappe.utils.get_url(
                f"/academy/verify-certificate?code={code}"
            ),
            "pdf_url": (
                "/api/method/frappe.utils.print_format.download_pdf"
                f"?doctype=Sales%20Order"
                f"&name={order.name}"
                f"&format=Course%20Certificate"
            ),
        })

    return certificates





# مسؤولة عن التأكد إن الطالب مسجل في الكورس ومسموح له يفتحه ولا لا
def get_active_enrollment_order(customer, course):
    """Find a submitted, paid or free enrollment for this student."""
    orders = frappe.get_all(
        "Sales Order",
        filters={
            "customer": customer,
            "docstatus": 1,
        },
        fields=["name", "grand_total", "status"],
        order_by="creation desc",
    )

    for order in orders:
        if not frappe.db.exists(
            "Sales Order Item",
            {"parent": order.name, "item_code": course},
        ):
            continue

        # Free courses can be accessed after order submission.
        if flt(order.grand_total) <= 0:
            return order.name

        invoice_names = frappe.get_all(
            "Sales Invoice Item",
            filters={
                "sales_order": order.name,
                "item_code": course,
                "docstatus": 1,
            },
            pluck="parent",
        )

        if not invoice_names:
            continue

        invoices = frappe.get_all(
            "Sales Invoice",
            filters={
                "name": ["in", list(set(invoice_names))],
                "docstatus": 1,
            },
            fields=["outstanding_amount"],
        )

        if invoices and all(
            flt(invoice.outstanding_amount) <= 0
            for invoice in invoices
        ):
            return order.name

    frappe.throw(
        _("You do not have an active enrollment for this course."),
        frappe.PermissionError,
    )



#مسؤولة عن تحديد هل الطالب خلص الكورس بالكامل، ولو خلصه تقفل الـ Sales Order
def check_course_completion(customer, course, order_name, user):
    """Close enrollment only after all lessons and quizzes are completed."""

    progress = get_course_progress(course, user)
    lessons_completed = (
        progress["total_lessons"] > 0
        and progress["completed_lessons"] == progress["total_lessons"]
    )

    if not lessons_completed:
        return False

    _lessons, quizzes = get_course_articles(course)

    for quiz in quizzes:
        attempts = get_quiz_attempts(quiz.name, user)

        quiz_passed = any(
            attempt.status == "Closed"
            for attempt in attempts
        )

        if not quiz_passed:
            return False

    order_status = frappe.db.get_value(
        "Sales Order",
        order_name,
        "status",
    )

    if order_status != "Closed":
        update_status = frappe.get_attr(
            "erpnext.selling.doctype.sales_order.sales_order.update_status"
        )

        original_user = frappe.session.user

        try:
            frappe.set_user("Administrator")
            update_status("Closed", order_name)
        finally:
            frappe.set_user(original_user)

    return True




@frappe.whitelist()
def get_course_outline(course):
    """Return lessons and quizzes for the enrolled student."""
    customer = get_student()
    get_active_enrollment_order(customer, course)

    lessons, quizzes = get_course_articles(course)
    completed = frappe.get_all(
        "ToDo",
        filters={
            "reference_type": "Help Article",
            "allocated_to": frappe.session.user,
            "status": "Closed",
        },
        pluck="reference_name",
    )
    completed = set(completed)

    progress = get_course_progress(course, frappe.session.user)

    def format_article(article, article_type):
        return {
            "name": article.name,
            "title": article.title,
            "type": article_type,
            "completed": article.name in completed,
        }

    return {
        "course": course,
        "lessons": [
            format_article(lesson, "Lesson")
            for lesson in lessons
        ],
        "quizzes": [
            format_article(quiz, "Quiz")
            for quiz in quizzes
        ],
        **progress,
    }


@frappe.whitelist()
def get_lesson(lesson):
    """Return lesson content after checking the student's enrollment."""
    customer = get_student()

    article = frappe.get_doc("Help Article", lesson)
    course = article.category

    if not course:
        frappe.throw(_("This lesson is not linked to a course."))

    get_active_enrollment_order(customer, course)

    lessons, _quizzes = get_course_articles(course)
    lesson_names = [item.name for item in lessons]

    if lesson not in lesson_names:
        frappe.throw(_("Lesson not found."))

    current_index = lesson_names.index(lesson)

    previous_lesson = (
        lessons[current_index - 1]
        if current_index > 0
        else None
    )

    next_lesson = (
        lessons[current_index + 1]
        if current_index < len(lessons) - 1
        else None
    )

    # Return the article content. The frontend should render this
    # as text until the server-side HTML sanitization is added.
    return {
        "name": article.name,
        "title": article.title,
        "course": course,
        "content": article.content or "",
        "previous": (
            {"name": previous_lesson.name, "title": previous_lesson.title}
            if previous_lesson else None
        ),
        "next": (
            {"name": next_lesson.name, "title": next_lesson.title}
            if next_lesson else None
        ),
    }


@frappe.whitelist(methods=["POST"])
def mark_lesson_complete(lesson):
    """Mark a lesson complete and check course completion."""

    customer = get_student()

    article = frappe.get_doc("Help Article", lesson)
    course = article.category

    if not course:
        frappe.throw(_("This lesson is not linked to a course."))

    order_name = get_active_enrollment_order(customer, course)

    lessons, _quizzes = get_course_articles(course)

    if lesson not in [item.name for item in lessons]:
        frappe.throw(_("Lesson not found."))

    user = frappe.session.user

    mark_article_complete(lesson, user)

    progress = get_course_progress(course, user)

    completed = check_course_completion(
        customer=customer,
        course=course,
        order_name=order_name,
        user=user,
    )

    return {
        **progress,
        "completed": completed,
    }




@frappe.whitelist()
def get_quiz(quiz):
    """Return quiz questions without exposing the answer key."""
    data = get_quiz_data(quiz)

    questions = []

    for question in data["questions"]:
        questions.append({
            "question": question["question"],
            "options": [
                option["text"]
                for option in question["options"]
            ],
        })

    return {
        "quiz": data["article"].name,
        "title": data["article"].title,
        "course": data["article"].category,
        "questions": questions,
        "attempts_left": data["attempts_left"],
        "max_attempts": data["max_attempts"],
        "passed": data["passed"],
        "pass_percentage": data["pass_percentage"],
    }


@frappe.whitelist(methods=["POST"])
def submit_quiz(quiz, answers):
    """Grade answers on the server and save the attempt as a ToDo."""
    if isinstance(answers, str):
        try:
            answers = json.loads(answers)
        except (TypeError, ValueError):
            frappe.throw(_("Invalid answers format."))

    if not isinstance(answers, list):
        frappe.throw(_("Answers must be a list."))

    data = get_quiz_data(quiz)

    if data["passed"]:
        frappe.throw(_("You have already passed this quiz."))

    if data["attempts_left"] <= 0:
        frappe.throw(_("You have no attempts left for this quiz."))

    questions = data["questions"]

    if len(answers) != len(questions):
        frappe.throw(_("Please answer every question."))

    correct_count = 0

    for index, question in enumerate(questions):
        selected_index = answers[index]

        if not isinstance(selected_index, int):
            frappe.throw(_("Invalid answer selection."))

        options = question["options"]

        if selected_index < 0 or selected_index >= len(options):
            frappe.throw(_("Invalid answer selection."))

        if options[selected_index]["correct"]:
            correct_count += 1

    total = len(questions)
    score = round((correct_count / total) * 100)
    passed = score >= data["pass_percentage"]

    attempt_name = create_quiz_attempt(
        quiz=quiz,
        user=frappe.session.user,
        score=score,
        passed=passed,
    )
    course_completed = False

    if passed:
        customer = get_student()
        course = data["article"].category

        order_name = get_active_enrollment_order(
            customer,
            course,
        )

        course_completed = check_course_completion(
            customer=customer,
            course=course,
            order_name=order_name,
            user=frappe.session.user,
        )

    remaining = max(0, data["attempts_left"] - 1)

    return {
        "success": True,
        "passed": passed,
        "score": score,
        "correct_answers": correct_count,
        "total_questions": total,
        "attempts_left": remaining,
        "attempt": attempt_name,
        "course_completed": course_completed,
        "message": (
            _("Congratulations! You passed the quiz.")
            if passed
            else _("You did not pass. You can try again if attempts remain.")
        ),
    }





# @frappe.whitelist(methods=["POST"])
# def create_payment_entry(
#     invoice_name,
#     amount,
#     mode_of_payment,
#     paid_to_account,
#     reference_no=None,
#     reference_date=None,
# ):
#     """Create and submit a Payment Entry against a Sales Invoice."""

#     # 1. Only Desk users can record payments.
#     user = frappe.session.user

#     if user == "Guest":
#         frappe.throw(_("Please log in."), frappe.PermissionError)

#     user_type = frappe.db.get_value("User", user, "user_type")

#     if user_type != "System User":
#         frappe.throw(
#             _("Only authorized staff can record payments."),
#             frappe.PermissionError,
#         )

#     allowed_roles = {
#         "Accounts User",
#         "Accounts Manager",
#         "System Manager",
#     }

#     if not allowed_roles.intersection(frappe.get_roles(user)):
#         frappe.throw(
#             _("You are not allowed to record payments."),
#             frappe.PermissionError,
#         )

#     # 2. Validate invoice.
#     invoice = frappe.get_doc("Sales Invoice", invoice_name)

#     if invoice.docstatus != 1:
#         frappe.throw(_("Sales Invoice must be submitted first."))

#     if invoice.outstanding_amount <= 0:
#         frappe.throw(_("This invoice is already fully paid."))

#     # 3. Validate amount.
#     amount = flt(amount)

#     if amount <= 0:
#         frappe.throw(_("Payment amount must be greater than zero."))

#     if amount > flt(invoice.outstanding_amount):
#         frappe.throw(
#             _("Payment amount cannot exceed the outstanding amount.")
#         )

#     # 4. Validate Mode of Payment.
#     if not frappe.db.exists(
#         "Mode of Payment",
#         {"name": mode_of_payment, "enabled": 1},
#     ):
#         frappe.throw(_("Invalid or disabled Mode of Payment."))

#     # 5. Validate receiving account.
#     account = frappe.get_doc("Account", paid_to_account)

#     if account.company != invoice.company:
#         frappe.throw(
#             _("Receiving account must belong to the invoice company.")
#         )

#     if account.is_group or not account.is_active:
#         frappe.throw(_("Please select an active ledger account."))

#     # 6. Build Payment Entry from the Sales Invoice.
#     payment = get_payment_entry(
#         "Sales Invoice",
#         invoice.name,
#     )

#     payment.mode_of_payment = mode_of_payment
#     payment.paid_to = paid_to_account
#     payment.paid_amount = amount
#     payment.received_amount = amount

#     # Allocate only the amount actually received.
#     if not payment.references:
#         frappe.throw(_("No invoice reference was generated."))

#     payment.references[0].allocated_amount = amount

#     # Optional reference details.
#     if reference_no:
#         payment.reference_no = reference_no

#     if reference_date:
#         payment.reference_date = reference_date

#     # 7. Save and submit.
#     payment.insert()
#     payment.submit()

#     # 8. Return updated invoice information.
#     invoice.reload()

#     return {
#         "success": True,
#         "payment_entry": payment.name,
#         "invoice": invoice.name,
#         "paid_amount": amount,
#         "outstanding_amount": invoice.outstanding_amount,
#         "status": invoice.status,
#         "message": _("Payment Entry created successfully."),
#     }
