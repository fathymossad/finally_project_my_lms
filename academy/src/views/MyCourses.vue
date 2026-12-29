
<template>
  <div class="my-courses-page">
    <div class="page-heading">
      <div>
        <span class="eyebrow">LEARNING SPACE</span>
        <h1>My Courses</h1>
        <p>Track your enrolled courses and continue your learning journey.</p>
      </div>

      <router-link to="/courses" class="explore-btn">
        Explore Courses
      </router-link>
    </div>

    <div class="summary-grid">
      <div class="summary-card">
        <div class="summary-icon">📚</div>
        <div>
          <span>Total Enrolled Courses</span>
          <h2>{{ courses.length }}</h2>
        </div>
      </div>

      <div class="summary-card">
        <div class="summary-icon">🎓</div>
        <div>
          <span>Completed Courses</span>
          <h2>{{ completedCourses }}</h2>
        </div>
      </div>
    </div>

    <div v-if="loading" class="message-box">Loading your courses...</div>

    <div v-else-if="error" class="message-box error">
      {{ error }}
      <button @click="loadCourses">Try Again</button>
    </div>

    <div v-else-if="courses.length === 0" class="empty-state">
      <div class="empty-icon">📖</div>
      <h2>No courses yet</h2>
      <p>You haven't enrolled in any courses yet.</p>
      <router-link to="/courses" class="explore-btn">
        Browse Courses
      </router-link>
    </div>

    <div v-else class="courses-grid">
      <div
        v-for="course in courses"
        :key="`${course.sales_order}-${course.course_code}`"
        class="course-card"
      >
        <div class="course-top">
          <div class="course-icon">📘</div>

          <span class="status" :class="statusClass(course.status)">
            {{ course.status }}
          </span>
        </div>

        <div class="course-info">
          <span class="course-code">{{ course.course_code }}</span>
          <h3>{{ course.course_name }}</h3>

          <div class="course-details">
            <div>
              <span>Enrollment Date</span>
              <strong>{{ formatDate(course.enrollment_date) }}</strong>
            </div>

            <div>
              <span>Amount</span>
              <strong>
                {{ formatAmount(course.amount, course.currency) }}
              </strong>
            </div>

            <div>
              <span>Total Lessons</span>
              <strong>{{ course.total_lessons || 0 }}</strong>
            </div>

            <div v-if="course.outstanding_amount > 0">
              <span>Outstanding</span>
              <strong class="outstanding">
                {{ formatAmount(course.outstanding_amount, course.currency) }}
              </strong>
            </div>
          </div>

          <div class="progress-section">
            <div class="progress-heading">
              <span>Learning Progress</span>
              <strong>{{ progressValue(course) }}%</strong>
            </div>

            <div class="progress-track">
              <div
                class="progress-fill"
                :style="{ width: `${progressValue(course)}%` }"
              ></div>
            </div>

            <span class="progress-caption">
              {{ course.completed_lessons || 0 }} of
              {{ course.total_lessons || 0 }} lessons completed
            </span>
          </div>
        </div>

        <div class="card-footer">
          <span>Order: {{ course.sales_order }}</span>

          <router-link
            v-if="canLearn(course)"
            :to="learningRoute(course)"
            class="course-action"
          >
            {{
              course.status === "Completed"
                ? "Review Course"
                : "Continue Learning"
            }}
            <span>→</span>
          </router-link>

          <span
            v-else-if="course.status === 'Pending Payment'"
            class="action-note"
            :title="course.invoice_names?.[0] || 'Invoice not available'"
          >
            {{ course.invoice_names?.[0] || "Payment pending" }}
          </span>

          <span v-else-if="course.status === 'Cancelled'" class="action-note">
            Cancelled
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { getMyCourses } from "@/api/learn";

const router = useRouter();

const courses = ref([]);
const loading = ref(false);
const error = ref("");

const completedCourses = computed(() => {
  return courses.value.filter((course) => course.status === "Completed").length;
});

async function loadCourses() {
  loading.value = true;
  error.value = "";

  try {
    const response = await getMyCourses();
    const data = response?.data?.message;

    courses.value = Array.isArray(data?.courses) ? data.courses : [];
  } catch (err) {
    console.error("Error loading courses:", err);

    error.value =
      err.response?.data?.message ||
      err.message ||
      "Could not load your courses. Please try again.";
  } finally {
    loading.value = false;
  }
}

function canLearn(course) {
  return ["Active", "Completed"].includes(course.status);
}

function learningRoute(course) {
  return {
    name: "LessonPlayer",
    params: {
      course: course.course_code,
    },
  };
}

function progressValue(course) {
  const value = Number(course.progress_percent) || 0;
  return Math.min(100, Math.max(0, value));
}

function statusClass(status) {
  return {
    active: status === "Active",
    pending: status === "Pending Payment",
    completed: status === "Completed",
    cancelled: status === "Cancelled",
  };
}

function formatDate(date) {
  if (!date) return "—";

  return new Date(`${date}T00:00:00`).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

function formatAmount(amount, currency) {
  try {
    return new Intl.NumberFormat("en-EG", {
      style: "currency",
      currency: currency || "EGP",
      maximumFractionDigits: 2,
    }).format(Number(amount) || 0);
  } catch {
    return `${Number(amount || 0).toFixed(2)} ${currency || "EGP"}`;
  }
}

onMounted(loadCourses);
</script>

<style scoped>
.my-courses-page {
  max-width: 1450px;
  margin: 0 auto;
  color: #e8edf7;
}

.page-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
}

.eyebrow {
  color: #8294b5;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 2px;
}

.page-heading h1 {
  margin: 8px 0;
  font-size: 32px;
  color: #000;
}

.page-heading p {
  margin: 0;
  color: #94a3b8;
}

.explore-btn {
  display: inline-block;
  padding: 12px 20px;
  border-radius: 9px;
  background: #4776e6;
  color: white;
  text-decoration: none;
  font-weight: 600;
  transition: 0.2s;
}

.explore-btn:hover {
  background: #315dcc;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(220px, 280px));
  gap: 18px;
  margin-bottom: 30px;
}

.summary-card {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 20px 25px;
  border: 1px solid #273750;
  border-radius: 14px;
  background: #17243a;
}

.summary-icon {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  flex-shrink: 0;
  border-radius: 12px;
  background: #263e68;
  font-size: 25px;
}

.summary-card span {
  color: #94a3b8;
  font-size: 13px;
}

.summary-card h2 {
  margin: 5px 0 0;
  color: white;
  font-size: 27px;
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 22px;
}

.course-card {
  overflow: hidden;
  border: 1px solid #273750;
  border-radius: 15px;
  background: #17243a;
  transition: transform 0.2s, border-color 0.2s;
}

.course-card:hover {
  transform: translateY(-4px);
  border-color: #4776e6;
}

.course-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #1c2d49;
}

.course-icon {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: #304a73;
  font-size: 23px;
}

.status {
  padding: 7px 11px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
}

.status.active {
  background: #123d32;
  color: #5ee0ad;
}

.status.pending {
  background: #493719;
  color: #f6c66a;
}

.status.completed {
  background: #263b68;
  color: #8eb4ff;
}

.status.cancelled {
  background: #48252b;
  color: #ff929d;
}

.course-info {
  padding: 20px;
}

.course-code {
  color: #7fa5ff;
  font-size: 12px;
  font-weight: 700;
}

.course-info h3 {
  min-height: 48px;
  margin: 8px 0 20px;
  color: #fff;
  font-size: 19px;
}

.course-details {
  display: grid;
  gap: 14px;
}

.course-details div {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.course-details span {
  color: #94a3b8;
  font-size: 13px;
}

.course-details strong {
  color: #e8edf7;
  font-size: 13px;
  text-align: right;
}

.course-details .outstanding {
  color: #f6c66a;
}

.progress-section {
  margin-top: 22px;
}

.progress-heading {
  display: flex;
  justify-content: space-between;
  margin-bottom: 9px;
}

.progress-heading span,
.progress-caption {
  color: #94a3b8;
  font-size: 12px;
}

.progress-heading strong {
  color: #7fa5ff;
  font-size: 12px;
}

.progress-track {
  height: 7px;
  overflow: hidden;
  border-radius: 20px;
  background: #293b55;
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
  background: #4776e6;
  transition: width 0.3s ease;
}

.progress-caption {
  display: block;
  margin-top: 8px;
  font-size: 11px;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  padding: 14px 20px;
  border-top: 1px solid #273750;
  color: #8294b5;
  font-size: 12px;
}

.course-action {
  color: #91b0ff;
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
  font-size: 20px;
}

.course-action:hover {
  color: #fff;
}

.course-action span {
  margin-left: 4px;
}

.action-note {
  color: #f6c66a;
  font-size: 11px;
  overflow-wrap: anywhere;
}

.message-box,
.empty-state {
  padding: 50px 20px;
  border: 1px solid #273750;
  border-radius: 14px;
  background: #17243a;
  color: #aab7ca;
  text-align: center;
}

.error {
  color: #ff929d;
}

.error button {
  display: block;
  margin: 15px auto 0;
  padding: 9px 16px;
  border: 0;
  border-radius: 8px;
  background: #4776e6;
  color: white;
  cursor: pointer;
}

.empty-icon {
  margin-bottom: 15px;
  font-size: 42px;
}

.empty-state h2 {
  color: white;
}

.empty-state p {
  margin-bottom: 22px;
  color: #94a3b8;
}

@media (max-width: 650px) {
  .page-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .page-heading h1 {
    font-size: 27px;
  }

  .summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
