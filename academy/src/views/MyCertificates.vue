
<template>
  <div class="certificates-page">
    <div class="page-header">
      <div>
        <p class="eyebrow">YOUR ACHIEVEMENTS</p>
        <h1>My Certificates</h1>
        <p class="subtitle">
          View and download the certificates you have earned.
        </p>
      </div>

      <button class="refresh-btn" @click="loadCertificates" :disabled="loading">
        {{ loading ? "Loading..." : "↻ Refresh" }}
      </button>
    </div>

    <div class="summary-card">
      <div class="summary-icon">🏆</div>
      <div>
        <p>Total Certificates</p>
        <h2>{{ certificates.length }}</h2>
      </div>
    </div>

    <div v-if="loading" class="state-message">Loading your certificates...</div>

    <div v-else-if="error" class="state-message error">
      {{ error }}
      <button @click="loadCertificates">Try Again</button>
    </div>

    <div v-else-if="certificates.length === 0" class="empty-state">
      <div class="empty-icon">🎓</div>
      <h2>No certificates yet</h2>
      <p>Complete a course to earn your first certificate.</p>
      <RouterLink to="/courses" class="courses-btn">
        Explore Courses
      </RouterLink>
    </div>

    <div v-else class="certificates-grid">
      <article
        v-for="certificate in certificates"
        :key="certificate.sales_order"
        class="certificate-card"
      >
        <div class="certificate-top">
          <div class="certificate-icon">🏅</div>
          <span class="status">Completed</span>
        </div>

        <h3>{{ certificate.course_name }}</h3>

        <p class="student-name">
          {{ certificate.student_name }}
        </p>

        <div class="certificate-info">
          <div>
            <span>Certificate ID</span>
            <strong>{{ certificate.sales_order }}</strong>
          </div>

          <div>
            <span>Issue Date</span>
            <strong>{{ formatDate(certificate.issue_date) }}</strong>
          </div>
        </div>

        <div class="certificate-actions">
          <a :href="certificate.pdf_url" target="_blank" class="download-btn">
            ↓ Download PDF
          </a>

          <button
            class="verify-btn"
            @click="verifyCertificate(certificate.verification_url)"
          >
            Verify
          </button>
        </div>
      </article>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { RouterLink } from "vue-router";
import { getMyCertificates } from "@/api/learn";

const certificates = ref([]);
const loading = ref(false);
const error = ref("");

async function loadCertificates() {
  loading.value = true;
  error.value = "";

  try {
    const response = await getMyCertificates();
    const data = response.data.message;

    certificates.value = Array.isArray(data) ? data : [];
  } catch (err) {
    console.error("Failed to load certificates:", err);

    error.value =
      err.response?.data?.message ||
      "Could not load your certificates. Please try again.";
  } finally {
    loading.value = false;
  }
}

function formatDate(date) {
  if (!date) return "—";

  return new Date(date).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function verifyCertificate(url) {
  if (url) {
    window.open(url, "_blank");
  }
}

onMounted(loadCertificates);
</script>

<style scoped>
.certificates-page {
  padding: 32px;
  max-width: 1200px;
  margin: auto;
  color: #17233d;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
}

.eyebrow {
  color: #64748b;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 2px;
  margin-bottom: 8px;
}

.page-header h1 {
  font-size: 32px;
  margin: 0 0 8px;
}

.subtitle {
  color: #718096;
  margin: 0;
}

.refresh-btn,
.verify-btn {
  border: 1px solid #dce3ed;
  background: #4776e6;
  color: white;
  padding: 11px 18px;
  border-radius: 9px;
  cursor: pointer;
  font-weight: 600;
}

.refresh-btn:hover {
  background: #315dcc;
}

.refresh-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.summary-card {
  display: flex;
  align-items: center;
  gap: 18px;
  background: white;
  padding: 22px;
  border: 1px solid #e8edf4;
  border-radius: 14px;
  width: fit-content;
  min-width: 230px;
  margin-bottom: 30px;
}

.summary-icon {
  width: 52px;
  height: 52px;
  display: grid;
  place-items: center;
  background: #fff4d8;
  border-radius: 12px;
  font-size: 26px;
}

.summary-card p {
  color: #718096;
  margin: 0 0 5px;
}

.summary-card h2 {
  margin: 0;
  font-size: 26px;
}

.certificates-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
  gap: 22px;
}

.certificate-card {
  background: white;
  border: 1px solid #e8edf4;
  border-radius: 15px;
  padding: 24px;
  box-shadow: 0 5px 20px rgba(20, 40, 80, 0.04);
}

.certificate-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.certificate-icon {
  font-size: 34px;
}

.status {
  background: #e7f8ef;
  color: #16834b;
  padding: 6px 11px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
}

.certificate-card h3 {
  font-size: 20px;
  margin: 0 0 8px;
  color: #263b63;
}

.student-name {
  color: #718096;
  margin-bottom: 22px;
}

.certificate-info {
  border-top: 1px solid #edf0f5;
  border-bottom: 1px solid #edf0f5;
  padding: 16px 0;
  display: grid;
  gap: 13px;
}

.certificate-info div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.certificate-info span {
  color: #718096;
  font-size: 13px;
}

.certificate-info strong {
  font-size: 13px;
  text-align: right;
  overflow-wrap: anywhere;
}

.certificate-actions {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.download-btn {
  flex: 1;
  text-align: center;
  text-decoration: none;
  background: #263b63;
  color: white;
  padding: 11px 10px;
  border-radius: 9px;
  font-size: 13px;
  font-weight: 600;
}

.download-btn:hover {
  background: #1b2c4d;
}

.verify-btn {
  padding: 11px 15px;
}

.state-message,
.empty-state {
  background: white;
  border: 1px solid #e8edf4;
  border-radius: 14px;
  padding: 45px 20px;
  text-align: center;
  color: #718096;
}

.state-message.error {
  color: #b42318;
}

.state-message button {
  display: block;
  margin: 15px auto 0;
  padding: 9px 16px;
  border: 0;
  border-radius: 8px;
  background: #263b63;
  color: white;
  cursor: pointer;
}

.empty-icon {
  font-size: 45px;
  margin-bottom: 12px;
}

.empty-state h2 {
  color: #263b63;
  margin-bottom: 8px;
}

.courses-btn {
  display: inline-block;
  margin-top: 15px;
  background: #263b63;
  color: white;
  padding: 11px 20px;
  border-radius: 9px;
  text-decoration: none;
}

@media (max-width: 650px) {
  .certificates-page {
    padding: 20px 15px;
  }

  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .page-header h1 {
    font-size: 27px;
  }

  .certificate-actions {
    flex-direction: column;
  }
}
</style>
