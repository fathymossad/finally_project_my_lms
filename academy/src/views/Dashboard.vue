
<script setup>
import { ref, computed, onMounted } from "vue";
import { RouterLink } from "vue-router";
import { getSessionInfo } from "@/api/session";
import { getMyCourses } from "@/api/learn";

const user = ref(null);
const myCourses = ref([]);
const loading = ref(true);
const error = ref("");

const userName = computed(() => user.value?.full_name || "Student");
const userImage = computed(() => user.value?.user_image || "");

const totalCourses = computed(() => myCourses.value.length);

const completedCourses = computed(
  () => myCourses.value.filter((course) => course.status === "Completed").length
);

const activeCourses = computed(
  () => myCourses.value.filter((course) => course.status === "Active").length
);

const recentCourses = computed(() => myCourses.value.slice(0, 3));

function statusClass(status) {
  return {
    active: status === "Active",
    pending: status === "Pending Payment",
    completed: status === "Completed",
    cancelled: status === "Cancelled",
  };
}

async function loadDashboard() {
  loading.value = true;
  error.value = "";

  try {
    const [sessionResponse, coursesResponse] = await Promise.all([
      getSessionInfo(),
      getMyCourses(),
    ]);

    const session = sessionResponse.data.message;
    const coursesData = coursesResponse.data.message;

    if (!session?.logged_in) {
      window.location.href = "/login";
      return;
    }

    // Keep the complete session object, not only session.user.
    user.value = session;

    myCourses.value = Array.isArray(coursesData?.courses)
      ? coursesData.courses
      : [];
  } catch (err) {
    console.error("Dashboard loading error:", err);

    error.value =
      err.response?.data?.message ||
      "Could not load dashboard data. Please try again.";
  } finally {
    loading.value = false;
  }
}

onMounted(loadDashboard);
</script>

<template>
  <div class="dashboard-page">
    <div v-if="loading" class="state-message">
      <div class="loader"></div>
      <p>Loading your dashboard...</p>
    </div>

    <div v-else-if="error" class="state-message error-state">
      <p>{{ error }}</p>
      <button class="primary-btn" @click="loadDashboard">Try Again</button>
    </div>

    <template v-else>
      <section class="welcome-section">
        <div class="welcome-content">
          <span class="eyebrow">STUDENT DASHBOARD</span>
          <h1>Welcome back, {{ userName }}!</h1>
          <p>
            Keep learning, track your progress, and continue building your
            skills.
          </p>
          <RouterLink to="/courses" class="primary-btn">
            Explore Courses
          </RouterLink>
        </div>

        <div class="welcome-avatar">
          <img v-if="userImage" :src="userImage" alt="Profile picture" />
          <span v-else>{{ userName.charAt(0).toUpperCase() }}</span>
        </div>
      </section>

      <section class="stats-grid">
        <article class="stat-card">
          <span class="stat-label">My Courses</span>
          <strong>{{ totalCourses }}</strong>
          <span class="stat-description">Total enrolled courses</span>
        </article>

        <article class="stat-card">
          <span class="stat-label">Active Courses</span>
          <strong>{{ activeCourses }}</strong>
          <span class="stat-description">Ready to continue</span>
        </article>

        <article class="stat-card">
          <span class="stat-label">Completed Courses</span>
          <strong>{{ completedCourses }}</strong>
          <span class="stat-description">Successfully completed</span>
        </article>
      </section>

      <section class="content-section">
        <div class="section-heading">
          <div>
            <span class="eyebrow">YOUR LEARNING</span>
            <h2>Continue Learning</h2>
            <p>Pick up where you left off.</p>
          </div>

          <RouterLink to="/student/my-courses" class="text-link">
            View All Courses →
          </RouterLink>
        </div>

        <div v-if="recentCourses.length" class="courses-list">
          <article
            v-for="course in recentCourses"
            :key="`${course.sales_order}-${course.course_code}`"
            class="learning-card"
          >
            <div class="course-info">
              <span class="course-code">{{ course.course_code }}</span>
              <h3>{{ course.course_name }}</h3>
              <p>Enrollment: {{ course.enrollment_date }}</p>

              <div class="progress-info">
                <span>Progress</span>
                <strong>{{ course.progress_percent || 0 }}%</strong>
              </div>

              <div class="progress-track">
                <div
                  class="progress-fill"
                  :style="{ width: `${course.progress_percent || 0}%` }"
                ></div>
              </div>

              <div class="course-footer">
                <span class="status-badge" :class="statusClass(course.status)">
                  {{ course.status }}
                </span>

                <span class="lessons-count">
                  {{ course.completed_lessons || 0 }} /
                  {{ course.total_lessons || 0 }} lessons
                </span>
              </div>
            </div>
          </article>
        </div>

        <div v-else class="empty-state">
          <h3>No courses yet</h3>
          <p>Start your learning journey by exploring our courses.</p>
          <RouterLink to="/courses" class="primary-btn">
            Browse Courses
          </RouterLink>
        </div>
      </section>

      <section class="content-section quick-actions">
        <div class="section-heading">
          <div>
            <span class="eyebrow">QUICK ACCESS</span>
            <h2>Quick Actions</h2>
          </div>
        </div>

        <div class="actions-grid">
          <RouterLink to="/courses" class="action-card">
            <span class="action-icon">⌕</span>
            <h3>Explore Courses</h3>
            <p>Discover new skills and courses.</p>
          </RouterLink>

          <RouterLink to="/student/my-courses" class="action-card">
            <span class="action-icon">▤</span>
            <h3>My Learning</h3>
            <p>Track your enrolled courses.</p>
          </RouterLink>

          <RouterLink to="/student/certificates" class="action-card">
            <span class="action-icon">◇</span>
            <h3>Certificates</h3>
            <p>View your earned certificates.</p>
          </RouterLink>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.dashboard-page {
  color: #e8edf5;
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.state-message {
  min-height: 300px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: #aab6c8;
}

.loader {
  width: 34px;
  height: 34px;
  border: 3px solid #26364a;
  border-top-color: #42c6b5;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.error-state {
  color: #ff8585;
}

.welcome-section {
  padding: 36px;
  border: 1px solid #26364a;
  border-radius: 20px;
  background: linear-gradient(120deg, #14283a, #173b4b);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}

.eyebrow {
  color: #42c6b5;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.6px;
}

.welcome-content h1 {
  margin: 12px 0;
  color: #fff;
  font-size: clamp(25px, 4vw, 36px);
}

.welcome-content p,
.section-heading p,
.action-card p {
  color: #aab6c8;
  line-height: 1.6;
}

.primary-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-top: 14px;
  padding: 11px 20px;
  border: 0;
  border-radius: 9px;
  background: #42c6b5;
  color: #10212d;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
}

.welcome-avatar {
  width: 88px;
  height: 88px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  overflow: hidden;
  border-radius: 50%;
  background: #42c6b5;
  color: #10212d;
  font-size: 34px;
  font-weight: 700;
}

.welcome-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.stat-card,
.learning-card,
.action-card {
  padding: 23px;
  border: 1px solid #26364a;
  border-radius: 15px;
  background: #142131;
}

.stat-card {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.stat-label {
  color: #aab6c8;
  font-size: 14px;
}

.stat-card strong {
  color: #fff;
  font-size: 32px;
}

.stat-description {
  color: #718198;
  font-size: 12px;
}

.content-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.section-heading h2 {
  margin: 8px 0 4px;
  color: #000;
  font-size: 25px;
}

.section-heading p {
  margin: 0;
  font-size: 13px;
}

.text-link {
  color: #42c6b5;
  text-decoration: none;
  font-size: 13px;
  font-weight: 700;
}

.courses-list {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.course-code {
  color: #42c6b5;
  font-size: 11px;
  font-weight: 700;
}

.course-info h3 {
  margin: 10px 0;
  color: #fff;
  font-size: 17px;
}

.course-info > p {
  color: #8493a8;
  font-size: 12px;
}

.progress-info,
.course-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.progress-info {
  margin-top: 22px;
  color: #aab6c8;
  font-size: 12px;
}

.progress-info strong {
  color: #42c6b5;
}

.progress-track {
  height: 7px;
  margin-top: 9px;
  overflow: hidden;
  border-radius: 20px;
  background: #26364a;
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
  background: #42c6b5;
}

.course-footer {
  margin-top: 18px;
}

.status-badge {
  padding: 5px 9px;
  border-radius: 20px;
  background: #26364a;
  color: #c6d2e2;
  font-size: 10px;
}

.status-badge.active {
  background: #164b42;
  color: #70e0c4;
}

.status-badge.pending {
  background: #55401e;
  color: #f3c66e;
}

.status-badge.completed {
  background: #1d3d59;
  color: #83c7ff;
}

.status-badge.cancelled {
  background: #512c35;
  color: #ff9aa8;
}

.lessons-count {
  color: #8493a8;
  font-size: 11px;
}

.empty-state {
  padding: 40px 20px;
  border: 1px dashed #34465c;
  border-radius: 15px;
  text-align: center;
}

.empty-state h3 {
  color: #fff;
}

.empty-state p {
  color: #aab6c8;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
}

.action-card {
  color: inherit;
  text-decoration: none;
  transition: transform 0.2s, border-color 0.2s;
}

.action-card:hover {
  transform: translateY(-3px);
  border-color: #42c6b5;
}

.action-icon {
  color: #42c6b5;
  font-size: 27px;
}

.action-card h3 {
  margin: 14px 0 7px;
  color: #fff;
  font-size: 16px;
}

.action-card p {
  margin: 0;
  font-size: 12px;
}

@media (max-width: 850px) {
  .courses-list,
  .actions-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .welcome-section {
    padding: 24px;
  }

  .welcome-avatar {
    width: 58px;
    height: 58px;
    font-size: 23px;
  }

  .stats-grid,
  .courses-list,
  .actions-grid {
    grid-template-columns: 1fr;
  }

  .section-heading {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
