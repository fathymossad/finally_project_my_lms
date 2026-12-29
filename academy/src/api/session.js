import api from "@/api/client";

export function getSessionInfo() {
	return api.get("/method/dv_academy.api.session.get_session_info");
}

export function getProfile() {
	return api.get("/method/dv_academy.api.profile.get_profile");
}

export function updateProfile(mobile, city) {
	return api.post("/method/dv_academy.api.profile.update_profile", {
		mobile,
		city,
	});
}
