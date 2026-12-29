import CourseDetails from "../views/CourseDetails.vue";
import api from "./client";

export function getCourses() {
	return api.get("/method/dv_academy.api.portal.get_courses");
}

export function getCourse(itemCode) {
	return api.get("/method/dv_academy.api.portal.get_course", {
		params: {
			item_code: itemCode,
		},
	});
}

export function getCourseBatches(itemCode) {
    return api.get("/method/dv_academy.api.portal.get_course_batches", {
        params: {
            item_code: itemCode,
        },
    });
}

export function getCourseLessons(itemCode) {
	return api.get("/method/dv_academy.api.portal.get_course_lessons", {
		params: {
			item_code: itemCode,
		},
	});
}

export function registerStudent(fullName, email, password, phone = null) {
	return api.post("/method/dv_academy.api.portal.register_student", {
		full_name: fullName,
		email,
		password,
		phone,
	});
}

export function verifyCertificate(code) {
	return api.get("/method/dv_academy.api.portal.verify_certificate", {
		params: {
			code: code,
		},
	});
}
