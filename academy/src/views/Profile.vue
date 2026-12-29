
<script setup>
import { ref, computed, onMounted } from "vue";
import { getProfile, updateProfile } from "@/api/session";

const profile = ref({
  full_name: "",
  email: "",
  user_image: "",
  mobile: "",
  city: "",
});

const originalProfile = ref({});
const loading = ref(true);
const saving = ref(false);
const error = ref("");
const success = ref("");

const hasChanges = computed(() => {
  return (
    profile.value.mobile !== originalProfile.value.mobile ||
    profile.value.city !== originalProfile.value.city ||
    profile.value.full_name !== originalProfile.value.full_name ||
    profile.value.email !== originalProfile.value.email
  );
});

async function loadProfile() {
  loading.value = true;
  error.value = "";
  success.value = "";

  try {
    const response = await getProfile();
    const data = response.data.message || {};

    profile.value = {
      full_name: data.full_name || "",
      email: data.email || "",
      user_image: data.user_image || "",
      mobile: data.mobile || "",
      city: data.city || "",
    };

    originalProfile.value = {
      mobile: profile.value.mobile,
      city: profile.value.city,
      full_name: profile.value.full_name,
      email: profile.value.email,
    };
  } catch (err) {
    console.error(err);
    error.value =
      err.response?.data?.exception || "Unable to load your profile.";
  } finally {
    loading.value = false;
  }
}

async function saveProfile() {
  if (!hasChanges.value || saving.value) return;

  saving.value = true;
  error.value = "";
  success.value = "";

  try {
    const response = await updateProfile(
      profile.value.mobile,
      profile.value.city,
      profile.value.full_name,
      profile.value.email
    );

    success.value =
      response.data.message?.message || "Profile updated successfully.";

    await loadProfile();
  } catch (err) {
    console.error(err);
    error.value =
      err.response?.data?.exception || "Unable to update your profile.";
  } finally {
    saving.value = false;
  }
}

onMounted(loadProfile);
</script>

<template>
  <div class="profile-page">
    <div class="page-heading">
      <div>
        <span class="eyebrow">ACCOUNT SETTINGS</span>
        <h1>My Profile</h1>
        <p>Manage your personal information and contact details.</p>
      </div>
    </div>

    <div v-if="loading" class="state-card">Loading your profile...</div>

    <div v-else-if="error && !profile.full_name" class="state-card">
      <p class="error">{{ error }}</p>
      <button class="retry-btn" @click="loadProfile">Try Again</button>
    </div>

    <div v-else class="profile-card">
      <div class="profile-cover"></div>

      <div class="profile-content">
        <div class="profile-identity">
          <div class="avatar">
            <img
              v-if="profile.user_image"
              :src="profile.user_image"
              alt="Profile photo"
            />
            <span v-else>
              {{ profile.full_name?.charAt(0)?.toUpperCase() || "S" }}
            </span>
          </div>

          <div class="identity">
            <h2>{{ profile.full_name || "Student" }}</h2>
            <p>{{ profile.email }}</p>
          </div>
        </div>

        <form @submit.prevent="saveProfile">
          <div class="form-heading">
            <h3>Personal Information</h3>
            <p>Your name and email are managed by your account.</p>
          </div>

          <div class="form-grid">
            <div class="form-group">
              <label>Full Name</label>
              <input
                v-model="profile.full_name"
                placeholder="Enter full name"
                required
              />
            </div>

            <div class="form-group">
              <label>Email Address</label>
              <input
                v-model="profile.email"
                type="email"
                placeholder="Enter email address"
                required
              />
            </div>

            <div class="form-group">
              <label>Mobile Number</label>
              <input
                v-model="profile.mobile"
                type="tel"
                placeholder="Enter mobile number"
                required
              />
            </div>

            <div class="form-group">
              <label>City</label>
              <input
                v-model="profile.city"
                type="text"
                placeholder="Enter your city"
                required
              />
            </div>
          </div>

          <p v-if="error" class="message error">{{ error }}</p>
          <p v-if="success" class="message success">{{ success }}</p>

          <div class="form-actions">
            <button type="submit" :disabled="saving || !hasChanges">
              {{ saving ? "Saving..." : "Save Changes" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.profile-page {
  max-width: 1100px;
  margin: 0 auto;
  padding: 10px 0 35px;
  color: #172033;
}

.page-heading {
  margin-bottom: 25px;
}

.eyebrow {
  color: #6366f1;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.5px;
}

.page-heading h1 {
  margin: 8px 0;
  font-size: 29px;
}

.page-heading p {
  margin: 0;
  color: #8791a3;
  font-size: 14px;
}

.profile-card {
  overflow: hidden;
  border: 1px solid #e8ebf1;
  border-radius: 16px;
  background: #fff;
  box-shadow: 0 8px 30px rgba(23, 32, 51, 0.04);
  position: relative;
}

.profile-cover {
  height: 140px;
  background: radial-gradient(
      circle at 80% 20%,
      rgba(129, 140, 248, 0.5),
      transparent 35%
    ),
    linear-gradient(120deg, #263b65, #5369ad);
}

.profile-content {
  padding: 0 32px 32px;
}

.profile-identity {
  display: flex;
  align-items: flex-end;
  gap: 18px;
  margin-bottom: 32px;
}

.avatar {
  display: grid;
  place-items: center;
  width: 90px;
  height: 90px;
  flex-shrink: 0;
  overflow: hidden;
  margin-top: -45px;
  border: 5px solid #fff;
  border-radius: 50%;
  background: #e7edff;
  color: #3458bb;
  font-size: 32px;
  font-weight: 700;
}

.avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.identity {
  padding-bottom: 5px;
}

.identity h2 {
  margin: 0 0 7px;
  font-size: 21px;
  position: absolute;
  top: 115px;
  color: #fff;
}

.identity p {
  margin: 0;
  color: #8791a3;
  font-size: 15px;
  position: absolute;
  top: 140px;
}

.form-heading {
  padding-bottom: 18px;
  border-bottom: 1px solid #edf0f5;
}

.form-heading h3 {
  margin: 0 0 7px;
  font-size: 17px;
}

.form-heading p {
  margin: 0;
  color: #8791a3;
  font-size: 13px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 22px;
  margin-top: 25px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.form-group label {
  color: #45516a;
  font-size: 13px;
  font-weight: 600;
}

.form-group input {
  width: 100%;
  padding: 13px 14px;
  border: 1px solid #dce2ec;
  border-radius: 9px;
  outline: none;
  background: #fff;
  color: #172033;
  font-size: 14px;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.form-group input:focus {
  border-color: #6366f1;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.form-group input:disabled {
  background: #f7f8fb;
  color: #8791a3;
  cursor: not-allowed;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 28px;
}

.form-actions button,
.retry-btn {
  padding: 12px 23px;
  border: 0;
  border-radius: 9px;
  background: #6366f1;
  color: white;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.form-actions button:disabled {
  background: #a5a7d8;
  cursor: not-allowed;
}

.message {
  margin-top: 20px;
  font-size: 13px;
}

.error {
  color: #dc4444;
}

.success {
  color: #15945a;
}

.state-card {
  padding: 45px 20px;
  border: 1px solid #e8ebf1;
  border-radius: 14px;
  background: #fff;
  color: #8791a3;
  text-align: center;
}

.retry-btn {
  margin-top: 10px;
}

@media (max-width: 650px) {
  .profile-content {
    padding: 0 18px 24px;
  }

  .profile-identity {
    align-items: center;
    gap: 12px;
  }

  .avatar {
    width: 72px;
    height: 72px;
    margin-top: -35px;
    font-size: 25px;
  }

  .identity h2 {
    font-size: 17px;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
