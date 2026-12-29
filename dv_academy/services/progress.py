
import frappe
from frappe import _



def get_course_articles(course):
    """Get all lessons and quizzes belonging to a course."""
    articles = frappe.get_all(
        "Help Article",
        filters={
            "category": course,
        },
        fields=["name", "title", "published"],
        order_by="title asc",
    )

    lessons = []
    quizzes = []

    for article in articles:
        if (article.title or "").startswith("Quiz ·"):
            quizzes.append(article)
        else:
            lessons.append(article)

    return lessons, quizzes


def get_course_progress(course, user):
    """Calculate lesson completion progress for one student."""
    lessons, _quizzes = get_course_articles(course)
    completed = get_completed_articles(user)

    total = len(lessons)

    done = sum(
        1 for lesson in lessons
        if lesson.name in completed
    )

    percentage = round(done / total * 100) if total else 0

    return {
        "total_lessons": total,
        "completed_lessons": done,
        "progress_percent": percentage,
    }



def get_completed_articles(user):
    """Return completed lesson names for one student."""
    return set(
        frappe.get_all(
            "ToDo",
            filters={
                "reference_type": "Help Article",
                "allocated_to": user,
                "status": "Closed",
            },
            pluck="reference_name",
        )
    )


def mark_article_complete(article_name, user):
    """Create or update one completion ToDo per student and lesson."""

    filters = {
        "reference_type": "Help Article",
        "reference_name": article_name,
        "allocated_to": user,
    }

    existing = frappe.db.exists("ToDo", filters)

    if existing:
        todo = frappe.get_doc("ToDo", existing)

        if todo.status == "Closed":
            return

        todo.status = "Closed"
        todo.save(ignore_permissions=True)
        return

    frappe.get_doc({
        "doctype": "ToDo",
        **filters,
        "status": "Closed",
        "description": _("Completed lesson: {0}").format(article_name),
    }).insert(ignore_permissions=True)
