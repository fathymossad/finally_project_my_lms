
<script setup>
import { reactive, ref } from "vue";
import { RouterLink, useRouter } from "vue-router";
import api from "@/api/client";

const router = useRouter();

const form = reactive({
  full_name: "",
  email: "",
  phone: "",
  password: "",
  confirm_password: "",
});

const loading = ref(false);
const errorMessage = ref("");
const successMessage = ref("");

function getServerError(error) {
  const serverMessages = error.response?.data?._server_messages;

  if (serverMessages) {
    try {
      const messages = JSON.parse(serverMessages);
      const firstMessage = messages?.[0];

      if (firstMessage) {
        try {
          const parsed = JSON.parse(firstMessage);
          return parsed.message || parsed;
        } catch {
          return firstMessage;
        }
      }
    } catch {
      // Fall through to the normal error message.
    }
  }

  return (
    error.response?.data?.message ||
    error.response?.data?.exception ||
    error.message ||
    "Registration failed. Please try again."
  );
}

async function register() {
  errorMessage.value = "";
  successMessage.value = "";

  if (!form.full_name.trim() || !form.email.trim()) {
    errorMessage.value = "Please enter your name and email.";
    return;
  }

  if (form.password.length < 8) {
    errorMessage.value = "Password must be at least 8 characters.";
    return;
  }

  if (form.password !== form.confirm_password) {
    errorMessage.value = "Passwords do not match.";
    return;
  }

  loading.value = true;

  try {
    const response = await api.post(
      "/method/dv_academy.api.portal.register_student",
      {
        full_name: form.full_name.trim(),
        email: form.email.trim(),
        phone: form.phone.trim(),
        password: form.password,
      }
    );

    const result = response.data?.message;

    // The backend returns the created customer and email.
    // It does not return result.success.
    if (!result?.customer || !result?.email) {
      throw new Error(
        "The registration response was incomplete. Please contact support."
      );
    }

    successMessage.value =
      "Your account has been created successfully. You can now sign in.";

    form.full_name = "";
    form.email = "";
    form.phone = "";
    form.password = "";
    form.confirm_password = "";

    window.setTimeout(() => {
      router.push("/login");
    }, 2000);
  } catch (error) {
    console.error("Registration error:", error);
    errorMessage.value = getServerError(error);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="register-page">
    <div class="register-container">
      <section class="welcome-section">
        <div class="welcome-content">
          <span class="brand">DV ACADEMY</span>

          <h1>Start Your Learning Journey</h1>

          <p>
            Create your account and discover courses designed to help you grow
            your skills.
          </p>

          <div class="welcome-footer">Learn. Practice. Grow.</div>
        </div>
      </section>

      <section class="form-section">
        <div class="form-wrapper">
          <div class="form-heading">
            <span class="small-label">CREATE ACCOUNT</span>
            <h2>Join DV Academy</h2>
            <p>Fill in your information to get started.</p>
          </div>

          <form @submit.prevent="register">
            <div class="form-group">
              <label for="full_name">Full Name</label>
              <input
                id="full_name"
                v-model.trim="form.full_name"
                type="text"
                placeholder="Enter your full name"
                autocomplete="name"
                required
              />
            </div>

            <div class="form-group">
              <label for="email">Email Address</label>
              <input
                id="email"
                v-model.trim="form.email"
                type="email"
                placeholder="example@email.com"
                autocomplete="email"
                required
              />
            </div>

            <div class="form-group">
              <label for="phone">Phone Number</label>
              <input
                id="phone"
                v-model.trim="form.phone"
                type="tel"
                placeholder="Enter your phone number"
                autocomplete="tel"
              />
            </div>

            <div class="form-group">
              <label for="password">Password</label>
              <input
                id="password"
                v-model="form.password"
                type="password"
                placeholder="At least 8 characters"
                autocomplete="new-password"
                minlength="8"
                required
              />
            </div>

            <div class="form-group">
              <label for="confirm_password">Confirm Password</label>
              <input
                id="confirm_password"
                v-model="form.confirm_password"
                type="password"
                placeholder="Confirm your password"
                autocomplete="new-password"
                required
              />
            </div>

            <p v-if="errorMessage" class="message error" role="alert">
              {{ errorMessage }}
            </p>

            <p v-if="successMessage" class="message success" role="status">
              {{ successMessage }}
            </p>

            <button type="submit" class="register-button" :disabled="loading">
              {{ loading ? "Creating Account..." : "Create Account" }}
            </button>
          </form>

          <div class="login-link">
            Already have an account?
            <RouterLink to="/login">Sign in</RouterLink>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 30px;
  background: #0b1120;
  color: #fff;
  font-family: Arial, sans-serif;
}

.register-container {
  width: 100%;
  max-width: 1100px;
  min-height: 700px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  overflow: hidden;
  border: 1px solid #273449;
  border-radius: 22px;
  background: #111c30;
  box-shadow: 0 25px 70px rgba(0, 0, 0, 0.35);
}

.welcome-section {
  display: flex;
  align-items: center;
  padding: 60px;
  background: linear-gradient(
      145deg,
      rgba(20, 39, 75, 0.9),
      rgba(16, 90, 112, 0.85)
    ),
    radial-gradient(circle at top left, #287c9c, #101b32);
}

.welcome-content {
  max-width: 420px;
}

.brand {
  display: inline-block;
  margin-bottom: 45px;
  color: #70d6d0;
  font-size: 14px;
  font-weight: 800;
  letter-spacing: 4px;
}

.welcome-section h1 {
  margin: 0 0 22px;
  font-size: 48px;
  line-height: 1.15;
}

.welcome-section p {
  color: #c1d0e2;
  font-size: 16px;
  line-height: 1.8;
}

.welcome-footer {
  margin-top: 65px;
  color: #70d6d0;
  font-size: 14px;
  letter-spacing: 2px;
}

.form-section {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 45px;
}

.form-wrapper {
  width: 100%;
  max-width: 390px;
}

.form-heading {
  margin-bottom: 28px;
}

.small-label {
  color: #70d6d0;
  font-size: 11px;
  font-weight: bold;
  letter-spacing: 2px;
}

.form-heading h2 {
  margin: 12px 0;
  font-size: 30px;
}

.form-heading p {
  color: #91a2b9;
  font-size: 14px;
}

.form-group {
  margin-bottom: 17px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #dce5f1;
  font-size: 13px;
}

.form-group input {
  width: 100%;
  box-sizing: border-box;
  padding: 13px 15px;
  border: 1px solid #34445d;
  border-radius: 9px;
  outline: none;
  background: #18263c;
  color: white;
  font-size: 14px;
}

.form-group input:focus {
  border-color: #70d6d0;
  box-shadow: 0 0 0 3px rgba(112, 214, 208, 0.1);
}

.form-group input::placeholder {
  color: #708199;
}

.register-button {
  width: 100%;
  margin-top: 8px;
  padding: 14px;
  border: none;
  border-radius: 9px;
  background: #42b8b1;
  color: #071b25;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
}

.register-button:hover {
  background: #62d1c9;
}

.register-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.message {
  padding: 12px;
  border-radius: 8px;
  font-size: 13px;
  line-height: 1.5;
}

.error {
  background: #4a202b;
  color: #ffb8c1;
}

.success {
  background: #173d37;
  color: #9af0d0;
}

.login-link {
  margin-top: 25px;
  color: #91a2b9;
  font-size: 13px;
  text-align: center;
}

.login-link a {
  color: #70d6d0;
  font-weight: bold;
  text-decoration: none;
}

@media (max-width: 800px) {
  .register-page {
    padding: 15px;
  }

  .register-container {
    grid-template-columns: 1fr;
  }

  .welcome-section {
    padding: 35px;
  }

  .welcome-section h1 {
    font-size: 34px;
  }

  .brand {
    margin-bottom: 25px;
  }

  .welcome-footer {
    margin-top: 25px;
  }

  .form-section {
    padding: 35px 25px;
  }
}
</style>
