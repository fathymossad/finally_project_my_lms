
<script setup>
import { ref, onMounted } from "vue";
import { RouterLink } from "vue-router";
import { getCourses } from "@/api/portal";

const courses = ref([]);
const loading = ref(false);
const errorMessage = ref("");

async function loadCourses() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const response = await getCourses();
    courses.value = response.data.message || [];
  } catch (error) {
    console.error("Failed to load courses:", error);
    errorMessage.value = "Unable to load courses right now.";
  } finally {
    loading.value = false;
  }
}

onMounted(loadCourses);
</script>

<template>
  <div class="home-page">
    <section class="hero">
      <div class="container hero-content">
        <div class="hero-text">
          <span class="hero-label">WELCOME TO DV ACADEMY</span>

          <h1>
            Build Your Skills.
            <span>Shape Your Future.</span>
          </h1>

          <p>
            Learn from industry experts, explore practical courses, and develop
            the skills you need to succeed in your career.
          </p>

          <div class="hero-actions">
            <RouterLink to="/courses" class="primary-btn">
              Explore Courses
            </RouterLink>

            <a href="#about" class="secondary-btn">Learn More</a>
          </div>

          <div class="hero-stats">
            <div>
              <h3>{{ courses.length }}+</h3>
              <span>Available Courses</span>
            </div>

            <div>
              <h3>Learn</h3>
              <span>At Your Own Pace</span>
            </div>

            <div>
              <h3>Grow</h3>
              <span>Your Career</span>
            </div>
          </div>
        </div>

        <div class="hero-image">
          <div class="image-card">
            <div class="image-placeholder">
              <span>DV</span>
              <p>Learn. Practice. Succeed.</p>
            </div>
          </div>

          <div class="floating-card">
            <span>✓</span>
            Learn at your own pace
          </div>
        </div>
      </div>
    </section>

    <section class="features-section" id="about">
      <div class="container">
        <div class="section-heading">
          <span>WHY CHOOSE US</span>
          <h2>Learning Made Better</h2>
          <p>Everything you need to improve your knowledge and skills.</p>
        </div>

        <div class="features-grid">
          <div class="feature-card">
            <div class="feature-icon">📚</div>
            <h3>Practical Courses</h3>
            <p>
              Learn through practical content designed for real-world skills.
            </p>
          </div>

          <div class="feature-card">
            <div class="feature-icon">🎓</div>
            <h3>Expert Instructors</h3>
            <p>Learn from experienced instructors in different fields.</p>
          </div>

          <div class="feature-card">
            <div class="feature-icon">🏆</div>
            <h3>Certificates</h3>
            <p>Earn certificates after successfully completing your courses.</p>
          </div>
        </div>
      </div>
    </section>

    <section class="featured-section">
      <div class="container">
        <div class="section-heading">
          <span>START LEARNING</span>
          <h2>Explore Our Courses</h2>
          <p>Discover courses that help you move forward in your career.</p>
        </div>

        <p v-if="loading" class="state-message">Loading courses...</p>

        <p v-else-if="errorMessage" class="state-message error">
          {{ errorMessage }}
        </p>

        <div v-else-if="courses.length" class="courses-grid">
          <div
            v-for="course in courses.slice(0, 3)"
            :key="course.name"
            class="course-card"
          >
            <span class="course-tag">COURSE</span>
            <h3>{{ course.item_name || course.name }}</h3>
            <p>
              {{
                course.description || "Explore this course and start learning."
              }}
            </p>

            <RouterLink :to="`/courses/${course.item_code}`" class="course-link">
              View Course →
            </RouterLink>
          </div>
        </div>

        <div v-else class="featured-card">
          <div>
            <h3>Discover Your Next Learning Journey</h3>
            <p>
              There are no courses available right now. Please check again
              later.
            </p>
          </div>

          <RouterLink to="/courses" class="primary-btn">
            View All Courses
          </RouterLink>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home-page {
  color: #172033;
}

.container {
  width: min(1150px, 90%);
  margin: auto;
}

.hero {
  background: linear-gradient(135deg, #101b36, #1c3970);
  color: white;
  padding: 90px 0;
  overflow: hidden;
}

.hero-content {
  display: grid;
  grid-template-columns: 1.2fr 0.8fr;
  align-items: center;
  gap: 60px;
}

.hero-label,
.section-heading span {
  color: #4d9cff;
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 2px;
}

.hero h1 {
  font-size: clamp(38px, 5vw, 58px);
  line-height: 1.15;
  margin: 22px 0;
}

.hero h1 span {
  color: #64aaff;
  display: block;
}

.hero-text > p {
  color: #c4d0e5;
  font-size: 17px;
  line-height: 1.8;
  max-width: 550px;
}

.hero-actions {
  display: flex;
  gap: 15px;
  margin-top: 30px;
  flex-wrap: wrap;
}

.primary-btn,
.secondary-btn {
  display: inline-block;
  text-decoration: none;
  padding: 14px 25px;
  border-radius: 8px;
  font-weight: 700;
  transition: 0.3s;
}

.primary-btn {
  background: #3988f7;
  color: white;
}

.primary-btn:hover {
  background: #2471dc;
  transform: translateY(-2px);
}

.secondary-btn {
  color: white;
  border: 1px solid #8194b8;
}

.secondary-btn:hover {
  background: #ffffff15;
}

.hero-stats {
  display: flex;
  gap: 40px;
  margin-top: 45px;
  flex-wrap: wrap;
}

.hero-stats h3 {
  font-size: 25px;
  margin: 0 0 5px;
}

.hero-stats span {
  color: #b8c6dd;
  font-size: 13px;
}

.hero-image {
  position: relative;
  padding: 20px;
}

.image-card {
  background: linear-gradient(145deg, #6aa9ff, #294e91);
  border-radius: 25px;
  padding: 15px;
  min-height: 330px;
  display: flex;
  align-items: center;
  justify-content: center;
  transform: rotate(3deg);
}

.image-placeholder {
  width: 100%;
  min-height: 300px;
  border: 1px solid #ffffff55;
  border-radius: 18px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #ffffff12;
}

.image-placeholder span {
  font-size: 90px;
  font-weight: 800;
}

.image-placeholder p {
  font-size: 17px;
}

.floating-card {
  position: absolute;
  bottom: 5px;
  left: -10px;
  background: white;
  color: #172033;
  padding: 17px;
  border-radius: 12px;
  box-shadow: 0 10px 30px #0003;
  font-size: 14px;
  font-weight: 700;
}

.floating-card span {
  color: #20a66a;
  margin-right: 8px;
}

.features-section,
.featured-section {
  padding: 85px 0;
}

.section-heading {
  text-align: center;
  margin-bottom: 45px;
}

.section-heading h2 {
  font-size: 34px;
  margin: 12px 0;
}

.section-heading p {
  color: #788397;
}

.features-grid,
.courses-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 25px;
}

.feature-card,
.course-card {
  padding: 30px;
  border: 1px solid #e8edf5;
  border-radius: 14px;
  transition: 0.3s;
}

.feature-card:hover,
.course-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 30px #17203312;
}

.feature-icon {
  font-size: 35px;
  margin-bottom: 15px;
}

.feature-card h3,
.course-card h3 {
  margin-bottom: 12px;
}

.feature-card p,
.course-card p {
  color: #788397;
  line-height: 1.7;
  margin: 0;
}

.featured-section {
  background: #f5f8fd;
}

.course-tag {
  color: #3988f7;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 1px;
}

.course-card h3 {
  font-size: 21px;
  margin-top: 14px;
}

.course-link {
  display: inline-block;
  margin-top: 20px;
  color: #2471dc;
  font-weight: 700;
  text-decoration: none;
}

.state-message {
  text-align: center;
  padding: 25px;
  color: #788397;
}

.state-message.error {
  color: #c0392b;
}

.featured-card {
  background: white;
  padding: 40px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 25px;
  box-shadow: 0 8px 30px #17203308;
}

.featured-card h3 {
  font-size: 25px;
  margin: 12px 0;
}

.featured-card p {
  color: #788397;
}

@media (max-width: 768px) {
  .hero {
    padding: 60px 0;
  }

  .hero-content {
    grid-template-columns: 1fr;
    gap: 35px;
  }

  .hero-stats {
    gap: 25px;
  }

  .features-grid,
  .courses-grid {
    grid-template-columns: 1fr;
  }

  .featured-card {
    flex-direction: column;
    align-items: flex-start;
  }

  .section-heading h2 {
    font-size: 28px;
  }
}
</style>
