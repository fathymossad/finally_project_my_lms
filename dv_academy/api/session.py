
import frappe

#معرفة حالة الجلسة وإرجاع بيانات المستخدم
@frappe.whitelist()
def get_session_info():
    if frappe.session.user == "Guest":
        return {
            "logged_in": False
        }

    user = frappe.get_doc("User", frappe.session.user)

    return {
        "logged_in": True,
        "user": user.name,
        "full_name": user.full_name,
        "email": user.email,
        "user_image": user.user_image,
    }
