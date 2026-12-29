
<script setup>
import { ref, watch, onMounted, onBeforeUnmount } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getLoggedUser } from "@/api/learn";
import api from "@/api/client";

const route = useRoute();
const router = useRouter();

const menuOpen = ref(false);
const loggedUser = ref("Guest");
const authLoading = ref(true);

const isLoggedIn = ref(false);

const toggleMenu = () => (menuOpen.value = !menuOpen.value);
const closeMenu = () => (menuOpen.value = false);

// Check whether the current visitor is logged in
const checkAuth = async () => {
  try {
    const response = await getLoggedUser();

    loggedUser.value = response.data.message || "Guest";

    isLoggedIn.value =
      loggedUser.value !== "Guest" && loggedUser.value !== "Guest User";
  } catch (error) {
    const status = error.response?.status;

    if (status === 401 || status === 403) {
      loggedUser.value = "Guest";
      isLoggedIn.value = false;
    } else {
      console.error("Could not check login status:", error);
    }
  } finally {
    authLoading.value = false;
  }
};

// Logout
const logout = async () => {
  try {
    await api.post("/method/logout");

    loggedUser.value = "Guest";
    isLoggedIn.value = false;
    closeMenu();

    await router.push("/");
  } catch (error) {
    console.error("Logout failed:", error);
    alert("Could not log out. Please try again.");
  }
};

// Close mobile menu and refresh login status after navigation
watch(
  () => route.fullPath,
  () => {
    closeMenu();
    checkAuth();
  }
);

// Esc closes the mobile menu
const onKeydown = (e) => {
  if (e.key === "Escape") closeMenu();
};

onMounted(() => {
  checkAuth();
  window.addEventListener("keydown", onKeydown);
});

onBeforeUnmount(() => {
  window.removeEventListener("keydown", onKeydown);
});
</script>

<template>
  <header class="navbar">
    <div class="navbar-container">
      <RouterLink to="/" class="brand">
        <span class="brand-logo" aria-hidden="true">DV</span>
        <span>Academy</span>
      </RouterLink>

      <button
        type="button"
        class="menu-toggle"
        :aria-expanded="menuOpen"
        aria-controls="main-nav"
        :aria-label="menuOpen ? 'Close navigation' : 'Open navigation'"
        @click="toggleMenu"
      >
        <span aria-hidden="true">{{ menuOpen ? "✕" : "☰" }}</span>
      </button>

      <nav
        id="main-nav"
        class="nav-links"
        :class="{ 'menu-open': menuOpen }"
        aria-label="Main"
      >
        <RouterLink to="/" exact-active-class="active">Home</RouterLink>
        <RouterLink to="/courses" active-class="active">Courses</RouterLink>

        <template v-if="!authLoading && isLoggedIn">
          <RouterLink to="/student" active-class="active">
            Dashboard
          </RouterLink>

          <!-- <RouterLink to="/student/my-courses" active-class="active">
            My Courses
          </RouterLink>

          <RouterLink to="/student/profile" active-class="active">
            My Account
          </RouterLink> -->

          <button class="mobile-logout" @click="logout">Logout</button>
        </template>

        <template v-else-if="!authLoading">
          <RouterLink to="/login" class="mobile-login">
            Login <span aria-hidden="true">→</span>
          </RouterLink>

          <RouterLink to="/register" class="mobile-login">
            Register <span aria-hidden="true">→</span>
          </RouterLink>
        </template>
      </nav>

      <div class="desktop-actions" v-if="!authLoading">
        <template v-if="isLoggedIn">
          <button class="logout-btn" @click="logout">Logout</button>
        </template>

        <template v-else>
          <RouterLink to="/login" class="login-btn">
            Login <span aria-hidden="true">→</span>
          </RouterLink>

          <RouterLink to="/register" class="register-btn">
            Register
          </RouterLink>
        </template>
      </div>
    </div>
  </header>
</template>

<style scoped>
.navbar {
  --dv-blue: #0033fa;
  --dv-blue-2: #0052fa;
  --dv-cyan: #009eff;
  --dv-ink: #24282b;

  position: sticky;
  top: 0;
  z-index: 100;
  width: 100%;
  background: var(--dv-ink);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.navbar-container {
  max-width: 1200px;
  min-height: 76px;
  margin: auto;
  padding: 0 25px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  color: #fff;
  font-size: 21px;
  font-weight: 800;
  text-decoration: none;
  white-space: nowrap;
}

.brand-logo {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: linear-gradient(135deg, var(--dv-cyan), var(--dv-blue));
  color: #fff;
  font-size: 16px;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 25px;
  margin-inline-end: auto;
  margin-inline-start: 20px;
}

.nav-links a {
  position: relative;
  padding: 6px 0;
  color: #b5bdc9;
  font-size: 14px;
  font-weight: 500;
  text-decoration: none;
  transition: color 0.2s;
}

.nav-links a:hover,
.nav-links a.active {
  color: #fff;
}

.nav-links a.active::after {
  content: "";
  position: absolute;
  inset-inline: 0;
  bottom: -4px;
  height: 2px;
  border-radius: 2px;
  background: var(--dv-cyan);
}

.desktop-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.login-btn,
.register-btn,
.logout-btn {
  padding: 11px 18px;
  border: 0;
  border-radius: 9px;
  background: var(--dv-blue-2);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  text-decoration: none;
  cursor: pointer;
  transition: background 0.2s, transform 0.2s;
}

.register-btn {
  background: transparent;
  border: 1px solid #657080;
}

.logout-btn {
  background: #b83232;
}

.login-btn:hover,
.register-btn:hover,
.logout-btn:hover {
  transform: translateY(-2px);
}

.login-btn:hover {
  background: var(--dv-blue);
}

.register-btn:hover {
  background: #3a4047;
}

.logout-btn:hover {
  background: #922727;
}

.login-btn span,
.mobile-login span {
  margin-inline-start: 6px;
}

.menu-toggle,
.mobile-login,
.mobile-logout {
  display: none;
}

.brand:focus-visible,
.nav-links a:focus-visible,
.login-btn:focus-visible,
.register-btn:focus-visible,
.logout-btn:focus-visible,
.menu-toggle:focus-visible {
  outline: 3px solid var(--dv-cyan);
  outline-offset: 3px;
  border-radius: 8px;
}

@media (max-width: 768px) {
  .navbar-container {
    min-height: 68px;
    padding: 0 18px;
  }

  .menu-toggle {
    display: block;
    padding: 8px 12px;
    border: 1px solid #4a5058;
    border-radius: 8px;
    background: transparent;
    color: #fff;
    font-size: 20px;
    cursor: pointer;
  }

  .nav-links {
    display: none;
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    margin: 0;
    padding: 22px;
    flex-direction: column;
    align-items: stretch;
    gap: 20px;
    background: var(--dv-ink);
    border-top: 1px solid #3a4047;
  }

  .nav-links.menu-open {
    display: flex;
  }

  .nav-links a.active::after {
    inset-inline: auto;
    width: 28px;
  }

  .desktop-actions {
    display: none;
  }

  .nav-links .mobile-login {
    display: block;
    padding: 12px;
    border-radius: 8px;
    background: var(--dv-blue-2);
    color: #fff;
    text-align: center;
  }

  .mobile-logout {
    display: block;
    padding: 12px;
    border: 0;
    border-radius: 8px;
    background: #b83232;
    color: #fff;
    cursor: pointer;
  }
}

@media (prefers-reduced-motion: reduce) {
  .nav-links a,
  .login-btn,
  .register-btn,
  .logout-btn {
    transition: none;
  }

  .login-btn:hover,
  .register-btn:hover,
  .logout-btn:hover {
    transform: none;
  }
}
</style>
