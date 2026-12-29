import api from "./client";

export function getLoggedUser() {
	return api.get("/method/frappe.auth.get_logged_user");
}

export function getMyCourses() {
	return api.get("/method/dv_academy.api.learn.get_my_courses");
}

export function enrollInCourse(course, batch = null, paymentAmount = null) {
	return api.post("/method/dv_academy.api.learn.enroll", {
		course,
		batch,
		payment_amount: paymentAmount,
	});
}

export function getMyCertificates() {
	return api.get("/method/dv_academy.api.learn.get_my_certificates");
}

export function getCourseOutline(course) {
	return api.get("/method/dv_academy.api.learn.get_course_outline", {
		params: { course },
	});
}

export function getLesson(lesson) {
	return api.get("/method/dv_academy.api.learn.get_lesson", {
		params: { lesson },
	});
}

export function markLessonComplete(lesson) {
	return api.post("/method/dv_academy.api.learn.mark_lesson_complete", {
		lesson,
	});
}

export function getQuiz(quiz) {
	return api.get("/method/dv_academy.api.learn.get_quiz", {
		params: { quiz },
	});
}

export function submitQuiz(quiz, answers) {
	return api.post("/method/dv_academy.api.learn.submit_quiz", {
		quiz,
		answers: JSON.stringify(answers),
	});
}
