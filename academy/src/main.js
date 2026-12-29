import { createApp, reactive } from "vue";
import App from "./App.vue";
import "./style.css";

import router from "./router";
import resourceManager from "../../../doppio/libs/resourceManager";
import call from "../../../doppio/libs/controllers/call";
import socket from "../../../doppio/libs/controllers/socket";
import Auth from "../../../doppio/libs/controllers/auth";

const app = createApp(App);
const auth = reactive(new Auth());

app.use(router);
app.use(resourceManager);

app.provide("$auth", auth);
app.provide("$call", call);
app.provide("$socket", socket);

function refreshAuthState() {
	const cookies = Object.fromEntries(
		document.cookie
			.split("; ")
			.filter(Boolean)
			.map((part) => {
				const index = part.indexOf("=");
				return [part.slice(0, index), decodeURIComponent(part.slice(index + 1))];
			}),
	);

	auth.cookie = cookies;
	auth.isLoggedIn = Boolean(cookies.user_id) && cookies.user_id !== "Guest";
}

router.beforeEach((to, from, next) => {
	refreshAuthState();

	const isAdministrator = auth.cookie?.user_id === "Administrator";

	if (to.matched.some((record) => record.meta.requiresAuth)) {
		if (!auth.isLoggedIn || isAdministrator) {
			return next({
				name: "Login",
				query: { route: to.fullPath },
			});
		}
	}

	if (to.matched.some((record) => record.meta.isLoginPage)) {
		if (auth.isLoggedIn && !isAdministrator) {
			return next({ name: "Dashboard" });
		}
	}

	next();
});

app.mount("#app");
