import axios from "axios";

const api = axios.create({
	baseURL: "/api",
	withCredentials: true,
	headers: {
		"Content-Type": "application/json",
	},
});

api.interceptors.request.use((config) => {
	const method = (config.method || "get").toLowerCase();

	if (["post", "put", "patch", "delete"].includes(method)) {
		const token = window.csrf_token;

		if (!token) {
			throw new Error("Frappe CSRF token is missing.");
		}

		config.headers["X-Frappe-CSRF-Token"] = token;
	}

	return config;
});

export default api;
