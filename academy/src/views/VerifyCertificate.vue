
<template>
  <div class="verify-page">
    <div class="verify-card">
      <div v-if="loading" class="state">
        <div class="loader"></div>
        <h2>Verifying Certificate...</h2>
        <p>Please wait while we check the certificate.</p>
      </div>

      <div v-else-if="error" class="state">
        <div class="result-icon invalid">✕</div>
        <h2>Unable to Verify</h2>
        <p>{{ error }}</p>
      </div>

      <div v-else-if="certificate?.valid" class="result">
        <div class="result-icon valid">✓</div>
        <p class="eyebrow">CERTIFICATE VERIFICATION</p>
        <h1>Valid Certificate</h1>
        <p class="description">
          This certificate is authentic and has been successfully verified.
        </p>

        <div class="details">
          <div>
            <span>Student Name</span>
            <strong>{{ certificate.student_name }}</strong>
          </div>

          <div>
            <span>Course</span>
            <strong>{{ certificate.course_title }}</strong>
          </div>

          <div>
            <span>Issue Date</span>
            <strong>{{ formatDate(certificate.issue_date) }}</strong>
          </div>
        </div>

        <div class="valid-note">✓ Verified by DV Academy</div>
      </div>

      <div v-else class="state">
        <div class="result-icon invalid">✕</div>
        <p class="eyebrow">CERTIFICATE VERIFICATION</p>
        <h1>Invalid Certificate</h1>
        <p>
          We couldn't verify this certificate. The code may be incorrect or the
          certificate may no longer be valid.
        </p>
      </div>

      <RouterLink to="/" class="home-link"> Back to Home </RouterLink>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, RouterLink } from "vue-router";
import api from "@/api/client";

const route = useRoute();

const loading = ref(true);
const error = ref("");
const certificate = ref(null);

async function verifyCertificate() {
  const code = route.query.code;

  if (!code || typeof code !== "string") {
    loading.value = false;
    certificate.value = { valid: false };
    return;
  }

  try {
    const response = await api.get(
      "/method/dv_academy.api.portal.verify_certificate",
      {
        params: { code },
      }
    );

    certificate.value = response.data.message;
  } catch (err) {
    console.error("Certificate verification failed:", err);

    error.value =
      err.response?.data?.message ||
      "Something went wrong while verifying the certificate.";
  } finally {
    loading.value = false;
  }
}

function formatDate(date) {
  if (!date) return "—";

  return new Date(date).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
}

onMounted(verifyCertificate);
</script>

<style scoped>
.verify-page {
  min-height: 75vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 35px 16px;
  background: #f4f6fa;
}

.verify-card {
  width: 100%;
  max-width: 650px;
  background: white;
  padding: 40px;
  border-radius: 18px;
  box-shadow: 0 10px 35px rgba(20, 40, 80, 0.08);
  text-align: center;
}

.result-icon {
  width: 76px;
  height: 76px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  margin: 0 auto 22px;
  font-size: 38px;
  font-weight: bold;
}

.result-icon.valid {
  background: #e6f8ee;
  color: #16834b;
}

.result-icon.invalid {
  background: #fdecec;
  color: #d92d20;
}

.eyebrow {
  color: #718096;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 2px;
}

.verify-card h1 {
  color: #263b63;
  font-size: 30px;
  margin: 10px 0;
}

.verify-card h2 {
  color: #263b63;
}

.description,
.state p {
  color: #718096;
  line-height: 1.7;
}

.details {
  text-align: left;
  margin-top: 30px;
  border: 1px solid #e8edf4;
  border-radius: 12px;
  padding: 8px 20px;
}

.details div {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  padding: 16px 0;
  border-bottom: 1px solid #edf0f5;
}

.details div:last-child {
  border-bottom: none;
}

.details span {
  color: #718096;
}

.details strong {
  color: #263b63;
  text-align: right;
}

.valid-note {
  margin-top: 22px;
  padding: 13px;
  background: #e6f8ee;
  color: #16834b;
  border-radius: 9px;
  font-weight: 600;
}

.home-link {
  display: inline-block;
  margin-top: 28px;
  color: #263b63;
  font-weight: 600;
  text-decoration: none;
}

.home-link:hover {
  text-decoration: underline;
}

.loader {
  width: 38px;
  height: 38px;
  border: 4px solid #e8edf4;
  border-top-color: #263b63;
  border-radius: 50%;
  margin: 0 auto 20px;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 550px) {
  .verify-card {
    padding: 28px 18px;
  }

  .details div {
    flex-direction: column;
    gap: 6px;
  }

  .details strong {
    text-align: left;
  }
}
</style>
