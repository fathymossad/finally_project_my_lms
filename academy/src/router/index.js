import { createRouter, createWebHistory } from "vue-router";
import authRoutes from "./auth";

const routes = [
	// Public pages
	{
		path: "/",
		component: () => import("../layouts/PublicLayout.vue"),
		meta: { public: true },
		children: [
			{
				path: "",
				name: "Home",
				component: () => import("../views/Home.vue"),
			},
			{
				path: "courses",
				name: "Courses",
				component: () => import("../views/Courses.vue"),
			},
			{
				path: "courses/:route",
				name: "CourseDetails",
				component: () => import("../views/CourseDetails.vue"),
			},
			{
				path: "verify-certificate",
				name: "VerifyCertificate",
				component: () => import("../views/VerifyCertificate.vue"),
			},
		],
	},

	// Protected student pages
	{
		path: "/student",
		component: () => import("../layouts/StudentLayout.vue"),
		meta: { requiresAuth: true },
		children: [
			{
				path: "",
				name: "Dashboard",
				component: () => import("../views/Dashboard.vue"),
			},
			{
				path: "my-courses",
				name: "MyCourses",
				component: () => import("../views/MyCourses.vue"),
			},
			{
				path: "certificates",
				name: "MyCertificates",
				component: () => import("../views/MyCertificates.vue"),
			},
			{
				path: "profile",
				name: "Profile",
				component: () => import("../views/Profile.vue"),
			},
		],
	},

	// Learning pages use the StudentLayout too
	{
		path: "/learn",
		component: () => import("../layouts/StudentLayout.vue"),
		meta: { requiresAuth: true },
		children: [
			{
				path: ":course/:lesson?",
				name: "LessonPlayer",
				component: () => import("../views/LessonPlayer.vue"),
				props: true,
			},
			{
				path: ":course/quiz/:quiz",
				name: "Quiz",
				component: () => import("../views/Quiz.vue"),
				props: true,
			},
		],
	},

	// Login
	...authRoutes,

	// Not found
	{
		path: "/:pathMatch(.*)*",
		name: "NotFound",
		component: () => import("../views/NotFound.vue"),
	},
	{
		path: "/register",
		name: "Register",
		component: () => import("../views/Register.vue"),
		meta: { isRegisterPage: true },
	},
];

const router = createRouter({
	history: createWebHistory("/academy"),
	routes,
});

export default router;
