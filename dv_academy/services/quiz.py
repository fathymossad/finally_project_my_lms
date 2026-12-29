
import re

import frappe
from frappe import _

from html import unescape


def parse_quiz_content(content):
    """
    Expected format:

    ## Question text
    - [ ] Wrong answer
    - [x] Correct answer
    - [ ] Wrong answer
    """

    # Convert Help Article HTML content into plain text
    content = content or ""

    content = re.sub(
        r"</(?:p|div|li|h[1-6])\s*>",
        "\n",
        content,
        flags=re.IGNORECASE,
    )

    content = re.sub(
        r"<br\s*/?>",
        "\n",
        content,
        flags=re.IGNORECASE,
    )

    content = re.sub(r"<[^>]+>", "", content)

    content = unescape(content)

    questions = []
    current_question = None

    for line in content.splitlines():
        line = line.strip()

        if line.startswith("## "):
            if current_question:
                questions.append(current_question)

            current_question = {
                "question": line[3:].strip(),
                "options": [],
            }
            continue

        match = re.match(r"^- \[([ xX])\]\s*(.+)$", line)

        if match and current_question:
            current_question["options"].append({
                "text": match.group(2).strip(),
                "correct": match.group(1).lower() == "x",
            })

    if current_question:
        questions.append(current_question)

    valid_questions = []

    for question in questions:
        options = question["options"]

        correct_answers = sum(
            1 for option in options if option["correct"]
        )

        if not question["question"] or len(options) < 2:
            continue

        if correct_answers != 1:
            frappe.throw(
                _("Each question must have exactly one correct answer.")
            )

        valid_questions.append(question)

    if not valid_questions:
        frappe.throw(
            _("No valid questions found. Check the quiz Markdown format.")
        )

    return valid_questions


def get_quiz_settings():
    settings = frappe.conf.get("academy") or {}

    try:
        max_attempts = int(settings.get("quiz_max_attempts", 3))
        pass_percentage = int(settings.get("quiz_pass_percent", 70))
    except (TypeError, ValueError):
        frappe.throw(_("Invalid quiz settings."))

    if max_attempts < 1:
        frappe.throw(_("Maximum quiz attempts must be at least 1."))

    if not 1 <= pass_percentage <= 100:
        frappe.throw(_("Quiz pass percentage must be between 1 and 100."))

    return {
        "max_attempts": max_attempts,
        "pass_percentage": pass_percentage,
    }


def get_quiz_attempts(quiz, user):
    return frappe.get_all(
        "ToDo",
        filters={
            "reference_type": "Help Article",
            "reference_name": quiz,
            "allocated_to": user,
        },
        fields=["name", "status", "description", "creation"],
        order_by="creation desc",
    )


def get_quiz_for_student(quiz):
    user = frappe.session.user

    if user == "Guest":
        frappe.throw(
            _("Please log in."),
            frappe.PermissionError,
        )

    article = frappe.get_doc("Help Article", quiz)

    if not (article.title or "").startswith("Quiz ·"):
        frappe.throw(_("This article is not a quiz."))

    if not article.category:
        frappe.throw(_("Quiz is not linked to a course."))

    from dv_academy.api.learn import (
        get_student,
        get_active_enrollment_order,
    )

    customer = get_student()

    get_active_enrollment_order(
        customer,
        article.category,
    )

    return article, user


def get_quiz_data(quiz):
    article, user = get_quiz_for_student(quiz)

    questions = parse_quiz_content(article.content)

    settings = get_quiz_settings()
    attempts = get_quiz_attempts(quiz, user)

    passed = any(
        attempt.status == "Closed"
        for attempt in attempts
    )

    used_attempts = len(attempts)

    return {
        "article": article,
        "questions": questions,
        "attempts": attempts,
        "passed": passed,
        "attempts_left": max(
            0,
            settings["max_attempts"] - used_attempts,
        ),
        "max_attempts": settings["max_attempts"],
        "pass_percentage": settings["pass_percentage"],
    }


def create_quiz_attempt(quiz, user, score, passed):
    status = "Closed" if passed else "Cancelled"

    todo = frappe.get_doc({
        "doctype": "ToDo",
        "reference_type": "Help Article",
        "reference_name": quiz,
        "allocated_to": user,
        "status": status,
        "description": _("Quiz attempt. Score: {0}%").format(score),
    })

    todo.insert(ignore_permissions=True)

    return todo.name
