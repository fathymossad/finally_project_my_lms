
<template>
  <div class="login-page">
    <section class="login-banner">
      <div class="brand">
        <div class="brand-icon">🎓</div>
        <span>DV Academy</span>
      </div>

      <div class="banner-content">
        <span class="eyebrow">YOUR LEARNING JOURNEY STARTS HERE</span>
        <h1>Learn Today.<br />Build Tomorrow.</h1>
        <p>
          Access your courses, track your progress, and develop the skills you
          need to build your future.
        </p>
      </div>

      <p class="copyright">© 2026 DV Academy. All rights reserved.</p>
    </section>

    <section class="login-content">
      <div class="login-card">
        <div class="mobile-brand">🎓 DV Academy</div>

        <span class="eyebrow">STUDENT PORTAL</span>
        <h2>Welcome back!</h2>
        <p class="login-description">
          Sign in to continue your learning journey.
        </p>

        <div v-if="errorMessage" class="login-error">
          {{ errorMessage }}
        </div>

        <form @submit.prevent="login">
          <div class="form-group">
            <label for="email">Email Address</label>
            <input
              id="email"
              v-model.trim="email"
              type="email"
              placeholder="student@example.com"
              autocomplete="username"
              required
            />
          </div>

          <div class="form-group">
            <label for="password">Password</label>

            <div class="password-wrapper">
              <input
                id="password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Enter your password"
                autocomplete="current-password"
                required
              />

              <button type="button" @click="showPassword = !showPassword">
                {{ showPassword ? "Hide" : "Show" }}
              </button>
            </div>
          </div>

          <button class="login-button" type="submit" :disabled="loading">
            {{ loading ? "Signing in..." : "Sign In" }}
          </button>
        </form>

        <p class="register-link">
          Don't have an account?
          <router-link to="/register">Create Account</router-link>
        </p>

        <router-link to="/" class="back-link"> ← Back to Courses </router-link>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, inject } from "vue";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const auth = inject("$auth");

const email = ref("");
const password = ref("");
const showPassword = ref(false);
const loading = ref(false);
const errorMessage = ref("");

async function login() {
  if (loading.value) return;

  loading.value = true;
  errorMessage.value = "";

  try {
    const response = await auth.login(email.value, password.value);

    if (response) {
      const destination = route.query.route;

      if (
        typeof destination === "string" &&
        destination.startsWith("/") &&
        !destination.startsWith("//")
      ) {
        await router.replace(destination);
      } else {
        await router.replace({ name: "Dashboard" });
      }
    } else {
      errorMessage.value = "Login failed. Please check your credentials.";
    }
  } catch (error) {
    console.error("Login error:", error);

    errorMessage.value =
      error.response?.data?.message ||
      error.message ||
      "Unable to login. Please check your email and password.";
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  background: #0f172a;
  color: #fff;
  font-family: Arial, sans-serif;
}

.login-banner {
  width: 50%;
  padding: 55px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: linear-gradient(135deg, #1d4ed8, #312e81, #0f172a);
}

.brand {
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 25px;
  font-weight: bold;
}

.brand-icon {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.15);
  font-size: 26px;
}

.banner-content {
  max-width: 520px;
}

.eyebrow {
  color: #60a5fa;
  font-size: 13px;
  font-weight: bold;
  letter-spacing: 1.5px;
}

.banner-content .eyebrow {
  color: #bfdbfe;
}

.banner-content h1 {
  color: #fff;
  font-size: 48px;
  line-height: 1.2;
  margin: 22px 0;
  font-weight: 700;
}

.banner-content p {
  color: #dbeafe;
  line-height: 1.8;
  font-size: 17px;
}

.copyright {
  color: #bfdbfe;
  font-size: 13px;
}

.login-content {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 35px;
}

.login-card {
  width: 100%;
  max-width: 420px;
}

.login-card h2 {
  color: #fff;
  font-size: 34px;
  margin: 15px 0 10px;
}

.login-description {
  color: #94a3b8;
  margin-bottom: 35px;
  font-size: 15px;
}

.form-group {
  margin-bottom: 22px;
}

.form-group label {
  display: block;
  color: #cbd5e1;
  font-size: 14px;
  margin-bottom: 9px;
  font-weight: 600;
}

.form-group input {
  width: 100%;
  box-sizing: border-box;
  padding: 15px;
  border: 1px solid #334155;
  border-radius: 10px;
  background: #1e293b;
  color: #fff;
  outline: none;
  font-size: 14px;
}

.form-group input:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
}

.form-group input::placeholder {
  color: #64748b;
}

.password-wrapper {
  position: relative;
}

.password-wrapper input {
  padding-right: 65px;
}

.password-wrapper button {
  position: absolute;
  right: 13px;
  top: 50%;
  transform: translateY(-50%);
  border: 0;
  background: transparent;
  color: #60a5fa;
  cursor: pointer;
}

.login-button {
  width: 100%;
  padding: 15px;
  margin-top: 8px;
  border: 0;
  border-radius: 10px;
  background: #2563eb;
  color: #fff;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: 0.2s;
}

.login-button:hover {
  background: #3b82f6;
}

.login-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.login-error {
  padding: 13px;
  margin-bottom: 20px;
  border: 1px solid #7f1d1d;
  border-radius: 9px;
  background: #450a0a;
  color: #fecaca;
  font-size: 14px;
}

.register-link {
  margin-top: 28px;
  text-align: center;
  color: #94a3b8;
  font-size: 14px;
}

.register-link a {
  color: #60a5fa;
  font-weight: bold;
  text-decoration: none;
  margin-left: 5px;
}

.back-link {
  display: block;
  margin-top: 28px;
  text-align: center;
  color: #64748b;
  text-decoration: none;
  font-size: 22px;
}

.back-link:hover,
.register-link a:hover {
  color: #fff;
}

.mobile-brand {
  display: none;
}

@media (max-width: 850px) {
  .login-banner {
    display: none;
  }

  .login-content {
    padding: 25px;
  }

  .mobile-brand {
    display: block;
    margin-bottom: 45px;
    font-size: 23px;
    font-weight: bold;
    text-align: center;
  }
}
</style>
