
<template>
  <div class="courses-page">
    <section class="courses-hero">
      <div class="container hero-content">
        <span class="hero-label">LEARN • BUILD • GROW</span>
        <h1>Explore Our Courses</h1>
        <p>Discover new skills and build your future with DV Academy.</p>

        <div class="search-box">
          <span>⌕</span>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search for a course..."
          />
          <button v-if="searchQuery" @click="searchQuery = ''">Clear</button>
        </div>
      </div>
    </section>

    <section class="courses-section container">
      <div class="section-heading">
        <div>
          <span class="section-label">START LEARNING</span>
          <h2>Available Courses</h2>
          <p>Find the right course for your learning journey.</p>
        </div>

        <span class="results-count">
          {{ filteredCourses.length }} Courses Found
        </span>
      </div>

      <div class="filters">
        <button
          v-for="category in categories"
          :key="category"
          :class="{ active: selectedCategory === category }"
          @click="selectedCategory = category"
        >
          {{ category }}
        </button>
      </div>

      <div v-if="loading" class="state-message">
        <div class="loader"></div>
        <p>Loading courses...</p>
      </div>

      <div v-else-if="error" class="state-message error-message">
        <h3>Something went wrong!</h3>
        <p>{{ error }}</p>
        <button class="retry-btn" @click="loadCourses">Try Again</button>
      </div>

      <div v-else-if="filteredCourses.length === 0" class="state-message">
        <h3>No courses found</h3>
        <p>Try another search or category.</p>
        <button class="retry-btn" @click="resetFilters">Reset Filters</button>
      </div>

      <div v-else class="courses-grid">
        <CourseCard
          v-for="course in filteredCourses"
          :key="course.item_code"
          :course="course"
        />
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { getCourses } from "@/api/portal";
import CourseCard from "@/components/CourseCard.vue";

const courses = ref([]);
const loading = ref(false);
const error = ref("");

const searchQuery = ref("");
const selectedCategory = ref("All");

// Build category filters from the actual courses returned by Frappe.
const categories = computed(() => {
  const groups = courses.value
    .map((course) => course.item_group)
    .filter(Boolean);

  return ["All", ...new Set(groups)];
});

const filteredCourses = computed(() => {
  const search = searchQuery.value.trim().toLowerCase();

  return courses.value.filter((course) => {
    const name = String(course.item_name || "").toLowerCase();
    const code = String(course.item_code || "").toLowerCase();
    const group = String(course.item_group || "");

    const matchesSearch = name.includes(search) || code.includes(search);

    const matchesCategory =
      selectedCategory.value === "All" || group === selectedCategory.value;

    return matchesSearch && matchesCategory;
  });
});

async function loadCourses() {
  loading.value = true;
  error.value = "";

  try {
    const response = await getCourses();
    const data = response?.data?.message;

    courses.value = Array.isArray(data) ? data : [];
  } catch (err) {
    console.error("Error loading courses:", err);
    error.value = "Unable to load courses. Please try again.";
    courses.value = [];
  } finally {
    loading.value = false;
  }
}

function resetFilters() {
  searchQuery.value = "";
  selectedCategory.value = "All";
}

onMounted(loadCourses);
</script>

<style scoped>
.courses-page {
  min-height: 100vh;
  background: #0f1726;
  color: white;
}

.container {
  max-width: 1200px;
  margin: auto;
  padding-left: 25px;
  padding-right: 25px;
}

.courses-hero {
  background: radial-gradient(circle at 80% 20%, #343b75 0, transparent 35%),
    linear-gradient(135deg, #18243b, #101827);
  padding: 85px 20px 95px;
  text-align: center;
}

.hero-content {
  max-width: 750px;
}

.hero-label,
.section-label {
  color: #818cf8;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 2px;
}

.courses-hero h1 {
  font-size: clamp(32px, 5vw, 48px);
  margin: 20px 0 15px;
}

.courses-hero p {
  color: #aab4c5;
  font-size: 16px;
  line-height: 1.7;
  margin-bottom: 30px;
}

.search-box {
  max-width: 600px;
  margin: auto;
  background: #1e293b;
  border: 1px solid #344256;
  border-radius: 12px;
  display: flex;
  align-items: center;
  padding: 7px 15px;
  gap: 12px;
}

.search-box span {
  color: #94a3b8;
  font-size: 25px;
}

.search-box input {
  flex: 1;
  min-width: 0;
  background: transparent;
  border: none;
  outline: none;
  color: white;
  font-size: 15px;
  padding: 12px 0;
}

.search-box input::placeholder {
  color: #8491a5;
}

.search-box button {
  border: none;
  background: transparent;
  color: #a5b4fc;
  cursor: pointer;
}

.courses-section {
  padding-top: 65px;
  padding-bottom: 50px;
}

.section-heading {
  display: flex;
  justify-content: space-between;
  align-items: end;
  gap: 20px;
  margin-bottom: 30px;
}

.section-heading h2 {
  font-size: 28px;
  margin: 10px 0;
}

.section-heading p {
  color: #9ca8ba;
  margin: 0;
  font-size: 14px;
}

.results-count {
  color: #a5b4fc;
  font-size: 13px;
  white-space: nowrap;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 30px;
}

.filters button {
  background: #1e293b;
  border: 1px solid #344256;
  color: #aab4c5;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.2s;
}

.filters button:hover,
.filters button.active {
  background: #6366f1;
  border-color: #6366f1;
  color: white;
}

.courses-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 25px;
}

.state-message {
  min-height: 250px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: #aab4c5;
  text-align: center;
  gap: 12px;
}

.state-message h3 {
  color: white;
  margin: 0;
}

.state-message p {
  margin: 0;
}

.loader {
  width: 38px;
  height: 38px;
  border: 4px solid #344256;
  border-top-color: #818cf8;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.retry-btn {
  background: #6366f1;
  color: white;
  border: none;
  padding: 11px 22px;
  border-radius: 8px;
  cursor: pointer;
  margin-top: 10px;
}

.retry-btn:hover {
  background: #4f46e5;
}

@media (max-width: 900px) {
  .courses-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .courses-hero {
    padding: 65px 15px;
  }

  .section-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .courses-grid {
    grid-template-columns: 1fr;
  }

  .courses-section {
    padding-top: 45px;
  }
}
</style>
