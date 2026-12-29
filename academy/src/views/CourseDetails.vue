<template>
  <div class="course-details-page">
    <router-link to="/courses" class="back-link">
      ← Back to Courses
    </router-link>

    <div v-if="loading" class="state-box">Loading course details...</div>

    <div v-else-if="error" class="state-box error">
      <p>{{ error }}</p>
      <button @click="loadCourse">Try Again</button>
    </div>

    <template v-else-if="course">
      <section class="course-hero">
        <div class="hero-content">
          <span class="course-category">
            {{ course.item_group || "Course" }}
          </span>

          <h1>{{ course.item_name }}</h1>

          <p>
            {{ course.description || "Start learning with DV Academy." }}
          </p>

          <div class="hero-meta">
            <span>{{ course.item_code }}</span>
            <span>{{ isFreeCourse ? "Free Course" : "Paid Course" }}</span>
          </div>
        </div>

        <div class="price-card">
          <span>Course Price</span>
          <h2>{{ formatPrice(course.price, course.currency) }}</h2>

          <button v-if="isEnrolled" class="enroll-btn enrolled-btn" disabled>
            Enrolled
          </button>

          <button
            v-else
            class="enroll-btn"
            :disabled="enrolling"
            @click="handleEnroll"
          >
            {{ enrolling ? "Processing..." : "Enroll Now" }}
          </button>

          <p class="price-note">
            Secure enrollment through your student account.
          </p>
        </div>
      </section>

      <!-- Available Events for paid courses -->
      <section v-if="!isFreeCourse" class="events-section">
        <div class="section-heading">
          <div>
            <span class="section-label">AVAILABLE SCHEDULES</span>
            <h2>Choose Your Event</h2>
            <p>Select the Event you want to join for this course.</p>
          </div>
          <span class="lessons-count">{{ courseEvents.length }} Available</span>
        </div>

        <div v-if="eventsLoading" class="curriculum-message">
          Loading available Events...
        </div>

        <div v-else-if="eventsError" class="curriculum-message error">
          {{ eventsError }}
          <button class="retry-lessons-btn" @click="loadCourseEvents">
            Try Again
          </button>
        </div>

        <div v-else-if="courseEvents.length" class="events-list">
          <label
            v-for="event in courseEvents"
            :key="event.name"
            class="event-card"
            :class="{ selected: selectedEvent === event.name }"
          >
            <input
              v-model="selectedEvent"
              type="radio"
              name="course-event"
              :value="event.name"
              :disabled="Number(event.available_seats) <= 0"
            />

            <div class="event-info">
              <h3>{{ event.subject || event.name }}</h3>
              <p v-if="event.starts_on || event.ends_on">
                {{ event.starts_on || "Date not set" }}
                <span v-if="event.ends_on"> — {{ event.ends_on }}</span>
              </p>
              <p v-if="event.description" class="event-description">
                {{ event.description }}
              </p>
              <span
                class="seats-label"
                :class="{ full: Number(event.available_seats) <= 0 }"
              >
                {{
                  Number(event.available_seats) > 0
                    ? `${event.available_seats} seats available`
                    : "Fully booked"
                }}
              </span>
            </div>

            <span class="event-check">
              {{ selectedEvent === event.name ? "Selected" : "Select" }}
            </span>
          </label>
        </div>

        <div v-else class="curriculum-message">
          No available Events for this course at the moment.
        </div>
      </section>

      <section class="course-content">
        <h2>About This Course</h2>
        <p>
          {{
            course.description || "Course description will be available soon."
          }}
        </p>
      </section>

      <section class="curriculum-section">
        <div class="section-heading">
          <div>
            <span class="section-label">WHAT YOU WILL LEARN</span>
            <h2>Course Curriculum</h2>
            <p>Explore the lessons included in this course.</p>
          </div>

          <span class="lessons-count">
            {{ courseLessons.length }} Lessons
          </span>
        </div>

        <div v-if="lessonsLoading" class="curriculum-message">
          Loading lessons...
        </div>

        <div v-else-if="lessonsError" class="curriculum-message error">
          {{ lessonsError }}
          <button class="retry-lessons-btn" @click="loadCourseLessons">
            Try Again
          </button>
        </div>

        <div v-else-if="courseLessons.length" class="lessons-list">
          <article
            v-for="(lesson, index) in courseLessons"
            :key="lesson.name"
            class="lesson-card"
          >
            <div class="lesson-number">
              {{ String(index + 1).padStart(2, "0") }}
            </div>

            <div class="lesson-info">
              <h3>{{ lesson.title }}</h3>
              <p v-if="lesson.content">{{ lesson.content }}</p>
              <p v-else class="no-description">
                No description available for this lesson.
              </p>
              <span v-if="lesson.level" class="lesson-level">
                {{ lesson.level }}
              </span>
            </div>

            <div class="lesson-icon" aria-hidden="true">▶</div>
          </article>
        </div>

        <div v-else class="curriculum-message">
          No lessons have been added to this course yet.
        </div>
      </section>
    </template>

    <!-- Paid Course Payment Popup -->
    <div
      v-if="showPaymentPopup"
      class="modal-overlay"
      @click.self="closePaymentPopup"
    >
      <div class="modal-card">
        <button class="modal-close" @click="closePaymentPopup">×</button>
        <div class="modal-icon">📚</div>
        <h2>Confirm Enrollment</h2>
        <p class="modal-description">You are about to enroll in:</p>
        <h3>{{ course?.item_name }}</h3>

        <div class="payment-info">
          <span>Full Course Price</span>
          <strong>
            {{ formatPrice(course?.price, course?.currency) }}
          </strong>
        </div>

        <div class="selected-event-summary">
          <span>Selected Event</span>
          <strong>{{ selectedEventLabel || "No Event selected" }}</strong>
        </div>

        <label class="payment-label" for="payment-amount">
          Payment Amount
        </label>

        <input
          id="payment-amount"
          v-model="paymentAmount"
          class="payment-input"
          type="number"
          min="0"
          step="0.01"
          placeholder="Enter full course price"
        />

        <p class="demo-note">
          You must enter the full course price to activate your enrollment. This
          is a demo payment simulation. No real money will be collected.
        </p>

        <p v-if="paymentError" class="payment-error">
          {{ paymentError }}
        </p>

        <div class="modal-actions">
          <button
            class="cancel-btn"
            :disabled="enrolling"
            @click="closePaymentPopup"
          >
            Cancel
          </button>

          <button
            class="confirm-btn"
            :disabled="enrolling || !selectedEvent"
            @click="confirmEnrollment"
          >
            {{ enrolling ? "Processing..." : "Confirm" }}
          </button>
        </div>
      </div>
    </div>

    <div v-if="successMessage" class="toast success">
      {{ successMessage }}
    </div>

    <div v-if="enrollError" class="toast failure">
      {{ enrollError }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import { useRoute, useRouter } from "vue-router";

import { getCourse, getCourseLessons, getCourseBatches } from "@/api/portal";

import { getLoggedUser, getMyCourses, enrollInCourse } from "@/api/learn";

const route = useRoute();
const router = useRouter();

const course = ref(null);

const courseLessons = ref([]);
const lessonsLoading = ref(false);
const lessonsError = ref("");

const courseEvents = ref([]);
const eventsLoading = ref(false);
const eventsError = ref("");
const selectedEvent = ref("");

const loading = ref(false);
const enrolling = ref(false);

const error = ref("");
const enrollError = ref("");
const successMessage = ref("");
const paymentError = ref("");

const showPaymentPopup = ref(false);

const loggedUser = ref("Guest");
const myCourses = ref([]);

const paymentAmount = ref("");

let messageTimer = null;

const isFreeCourse = computed(() => {
  return (
    course.value &&
    (course.value.is_free === true || Number(course.value.price) <= 0)
  );
});

const isEnrolled = computed(() => {
  if (!course.value) return false;

  return myCourses.value.some((item) => {
    const sameCourse = item.course_code === course.value.item_code;
    const activeEnrollment = ["Active", "Pending Payment"].includes(
      item.status
    );

    return sameCourse && activeEnrollment;
  });
});

const selectedEventLabel = computed(() => {
  const event = courseEvents.value.find(
    (item) => item.name === selectedEvent.value
  );

  if (!event) return "";

  return event.subject || event.name;
});

async function loadCourse() {
  loading.value = true;
  error.value = "";

  try {
    const response = await getCourse(route.params.route);
    const data = response?.data?.message;

    if (!data) {
      throw new Error("Course data was not returned.");
    }

    course.value = data;

    await Promise.all([
      loadStudentData(),
      loadCourseLessons(),
      isFreeCourse.value ? Promise.resolve() : loadCourseEvents(),
    ]);
  } catch (err) {
    console.error("Course details error:", err);

    error.value =
      err.response?.data?.message ||
      err.message ||
      "Could not load course details.";
  } finally {
    loading.value = false;
  }
}

async function loadCourseLessons() {
  if (!course.value?.item_code) return;

  lessonsLoading.value = true;
  lessonsError.value = "";

  try {
    const response = await getCourseLessons(course.value.item_code);
    courseLessons.value = response?.data?.message || [];
  } catch (err) {
    console.error("Course lessons error:", err);
    lessonsError.value =
      err.response?.data?.message || "Unable to load course lessons.";
  } finally {
    lessonsLoading.value = false;
  }
}

async function loadCourseEvents() {
  if (!course.value?.item_code) return;

  eventsLoading.value = true;
  eventsError.value = "";
  selectedEvent.value = "";

  try {
    const response = await getCourseBatches(course.value.item_code);
    courseEvents.value = response?.data?.message || [];
  } catch (err) {
    console.error("Course Events error:", err);
    eventsError.value =
      err.response?.data?.message || "Unable to load available Events.";
    courseEvents.value = [];
  } finally {
    eventsLoading.value = false;
  }
}

async function loadStudentData() {
  loggedUser.value = "Guest";
  myCourses.value = [];

  try {
    const response = await getLoggedUser();

    loggedUser.value = response?.data?.message || "Guest";

    if (loggedUser.value === "Guest" || loggedUser.value === "Guest User") {
      return;
    }

    const coursesResponse = await getMyCourses();
    myCourses.value = coursesResponse?.data?.message?.courses || [];
  } catch (err) {
    const status = err.response?.status;

    if (status !== 401 && status !== 403) {
      console.error("Student data error:", err);
    }

    loggedUser.value = "Guest";
    myCourses.value = [];
  }
}

function formatPrice(price, currency) {
  return new Intl.NumberFormat("en-EG", {
    style: "currency",
    currency: currency || "EGP",
    maximumFractionDigits: 2,
  }).format(Number(price) || 0);
}

function handleEnroll() {
  enrollError.value = "";
  successMessage.value = "";

  // Guest users must login first.
  if (loggedUser.value === "Guest" || loggedUser.value === "Guest User") {
    alert("You must log in first to enroll in this course.");

    router.push({
      name: "Login",
      query: {
        route: route.fullPath,
      },
    });

    return;
  }

  // Already enrolled.
  if (isEnrolled.value) return;

  // Free course: enroll directly without Event selection or payment.
  if (isFreeCourse.value) {
    confirmFreeEnrollment();
    return;
  }

  // Paid course: the student must select one available Event first.
  if (!selectedEvent.value) {
    paymentError.value = "Please select an Event for this course first.";
    return;
  }

  paymentAmount.value = String(course.value.price);
  paymentError.value = "";
  showPaymentPopup.value = true;
}

function closePaymentPopup() {
  if (enrolling.value) return;

  showPaymentPopup.value = false;
  paymentError.value = "";
}

async function confirmFreeEnrollment() {
  if (!course.value || enrolling.value) return;

  await submitEnrollment(null);
}

async function confirmEnrollment() {
  if (!course.value || enrolling.value) return;

  if (!selectedEvent.value) {
    paymentError.value = "Please select an Event for this course.";
    return;
  }

  const enteredAmount = Number(paymentAmount.value);
  const fullPrice = Number(course.value.price);

  if (
    paymentAmount.value === "" ||
    !Number.isFinite(enteredAmount) ||
    enteredAmount !== fullPrice
  ) {
    paymentError.value =
      "Please enter the full course price: " +
      formatPrice(fullPrice, course.value.currency);

    return;
  }

  await submitEnrollment(enteredAmount);
}

async function submitEnrollment(amount) {
  enrolling.value = true;
  enrollError.value = "";
  successMessage.value = "";

  try {
    // Paid course sends selected Event name; free course sends null.
    const eventName = isFreeCourse.value ? null : selectedEvent.value;

    const response = await enrollInCourse(
      course.value.item_code,
      eventName,
      amount
    );

    const enrollment = response?.data?.message;

    if (!enrollment) {
      throw new Error("Enrollment response is empty.");
    }

    showPaymentPopup.value = false;

    successMessage.value = enrollment.invoice
      ? `Enrollment successful! Invoice: ${enrollment.invoice} | Payment: ${enrollment.payment_entry}`
      : "Free course enrollment successful!";

    await loadStudentData();

    setTimeout(() => {
      router.push("/student/my-courses");
    }, 2000);
  } catch (err) {
    console.error("Enrollment error:", err);

    const message =
      err.response?.data?.message ||
      err.response?.data?._server_messages ||
      err.message ||
      "Could not enroll in this course.";

    const readableMessage = String(message);

    showPaymentPopup.value = false;

    if (readableMessage.toLowerCase().includes("already enrolled")) {
      enrollError.value = "You are already enrolled in this course.";
      await loadStudentData();
    } else {
      enrollError.value = readableMessage;
    }

    if (messageTimer) clearTimeout(messageTimer);

    messageTimer = setTimeout(() => {
      enrollError.value = "";
    }, 5000);
  } finally {
    enrolling.value = false;
  }
}

onMounted(loadCourse);

onBeforeUnmount(() => {
  if (messageTimer) clearTimeout(messageTimer);
});
</script>

<style scoped>
.course-details-page {
  max-width: 1250px;
  margin: 0 auto;
  color: #e8edf7;
}

.back-link {
  display: inline-block;
  margin-bottom: 25px;
  color: #91b0ff;
  text-decoration: none;
}

.course-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 310px;
  gap: 30px;
  align-items: center;
  padding: 40px;
  border: 1px solid #273750;
  border-radius: 18px;
  background: linear-gradient(130deg, #1d3151, #17243a 70%);
}

.course-category {
  display: inline-block;
  padding: 7px 12px;
  border-radius: 20px;
  background: #304a73;
  color: #a9c4ff;
  font-size: 12px;
  font-weight: 700;
}

.hero-content h1 {
  margin: 20px 0 12px;
  color: #fff;
  font-size: 36px;
}

.hero-content p {
  max-width: 650px;
  color: #aab7ca;
  line-height: 1.8;
}

.hero-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 25px;
}

.hero-meta span {
  padding: 8px 12px;
  border: 1px solid #3a4d69;
  border-radius: 8px;
  color: #c5d2e5;
  font-size: 12px;
}

.price-card {
  padding: 25px;
  border: 1px solid #3a4d69;
  border-radius: 15px;
  background: #111d30;
}

.price-card > span {
  color: #94a3b8;
  font-size: 13px;
}

.price-card h2 {
  margin: 10px 0 25px;
  color: #fff;
  font-size: 29px;
}

.enroll-btn,
.confirm-btn {
  width: 100%;
  padding: 13px;
  border: 0;
  border-radius: 9px;
  background: #4776e6;
  color: white;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
}

.enroll-btn:hover,
.confirm-btn:hover {
  background: #315dcc;
}

.enroll-btn:disabled,
.confirm-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.price-note {
  margin: 14px 0 0;
  color: #8294b5;
  font-size: 11px;
  text-align: center;
}

.events-section,
.course-content,
.curriculum-section {
  margin-top: 30px;
  padding: 30px;
  border: 1px solid #273750;
  border-radius: 15px;
  background: #17243a;
}

.section-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  margin-bottom: 25px;
}

.section-label {
  color: #91b0ff;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.5px;
}

.section-heading h2,
.course-content h2 {
  margin: 8px 0;
  color: #fff;
  font-size: 21px;
}

.section-heading p {
  margin: 0;
  color: #aab7ca;
  font-size: 13px;
  line-height: 1.7;
}

.lessons-count {
  padding: 9px 14px;
  border-radius: 20px;
  background: #304a73;
  color: #c5d7ff;
  font-size: 12px;
  white-space: nowrap;
}

.events-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.event-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 18px;
  border: 1px solid #30415d;
  border-radius: 12px;
  background: #111d30;
  cursor: pointer;
  transition: border-color 0.2s ease, background 0.2s ease;
}

.event-card:hover,
.event-card.selected {
  border-color: #4776e6;
  background: #1b2d49;
}

.event-card input {
  width: 18px;
  height: 18px;
  accent-color: #4776e6;
  flex-shrink: 0;
}

.event-info {
  flex: 1;
  min-width: 0;
}

.event-info h3 {
  margin: 0 0 8px;
  color: #fff;
  font-size: 16px;
}

.event-info p {
  margin: 0 0 7px;
  color: #aab7ca;
  font-size: 13px;
}

.event-info .event-description {
  line-height: 1.6;
}

.seats-label {
  display: inline-block;
  margin-top: 5px;
  color: #86efac;
  font-size: 12px;
}

.seats-label.full {
  color: #ff929d;
}

.event-check {
  color: #91b0ff;
  font-size: 12px;
  font-weight: 700;
}

.course-content p {
  color: #aab7ca;
  line-height: 1.8;
  white-space: pre-line;
}

.curriculum-section {
  margin-bottom: 30px;
}

.lessons-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.lesson-card {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 18px;
  border: 1px solid #30415d;
  border-radius: 12px;
  background: #111d30;
  transition: border-color 0.2s ease, transform 0.2s ease;
}

.lesson-card:hover {
  border-color: #5578bd;
  transform: translateY(-2px);
}

.lesson-number {
  display: grid;
  place-items: center;
  min-width: 38px;
  height: 38px;
  border-radius: 10px;
  background: #263c63;
  color: #a9c4ff;
  font-size: 13px;
  font-weight: 700;
}

.lesson-info {
  flex: 1;
  min-width: 0;
}

.lesson-info h3 {
  margin: 2px 0 9px;
  color: #fff;
  font-size: 16px;
}

.lesson-info p {
  margin: 0 0 10px;
  color: #aab7ca;
  font-size: 13px;
  line-height: 1.7;
}

.lesson-info .no-description {
  color: #8294b5;
  font-style: italic;
}

.lesson-level {
  display: inline-block;
  padding: 4px 9px;
  border-radius: 6px;
  background: #203b3a;
  color: #86efac;
  font-size: 11px;
}

.lesson-icon {
  padding-top: 5px;
  color: #91b0ff;
  font-size: 18px;
}

.curriculum-message {
  padding: 30px 10px;
  color: #aab7ca;
  text-align: center;
}

.curriculum-message.error {
  color: #ff929d;
}

.retry-lessons-btn {
  display: block;
  margin: 12px auto 0;
  padding: 8px 14px;
  border: 0;
  border-radius: 8px;
  background: #4776e6;
  color: #fff;
  cursor: pointer;
}

.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: #050b16cc;
  backdrop-filter: blur(5px);
}

.modal-card {
  position: relative;
  width: 100%;
  max-width: 430px;
  padding: 32px;
  border: 1px solid #354966;
  border-radius: 18px;
  background: #17243a;
  text-align: center;
  box-shadow: 0 20px 60px #0007;
}

.modal-close {
  position: absolute;
  top: 12px;
  right: 16px;
  border: 0;
  background: transparent;
  color: #aab7ca;
  font-size: 27px;
  cursor: pointer;
}

.modal-icon {
  margin-bottom: 12px;
  font-size: 35px;
}

.modal-card h2 {
  margin: 0 0 12px;
  color: #fff;
}

.modal-card h3 {
  margin: 10px 0 20px;
  color: #a9c4ff;
}

.modal-description {
  color: #aab7ca;
  line-height: 1.7;
}

.payment-info,
.selected-event-summary {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  margin: 15px 0;
  padding: 16px;
  border: 1px solid #354966;
  border-radius: 10px;
  color: #c5d2e5;
  text-align: left;
}

.payment-info strong,
.selected-event-summary strong {
  color: #fff;
  text-align: right;
}

.demo-note {
  margin: 15px 0;
  color: #f5c879;
  font-size: 12px;
  line-height: 1.6;
}

.modal-actions {
  display: flex;
  gap: 12px;
  margin-top: 22px;
}

.modal-actions button {
  flex: 1;
  padding: 12px;
  border-radius: 9px;
  font-weight: 700;
  cursor: pointer;
}

.cancel-btn {
  border: 1px solid #465a78;
  background: transparent;
  color: #c5d2e5;
}

.register-link {
  margin-top: 20px;
  border: 0;
  background: transparent;
  color: #91b0ff;
  cursor: pointer;
}

.state-box {
  padding: 45px 20px;
  border: 1px solid #273750;
  border-radius: 14px;
  background: #17243a;
  color: #aab7ca;
  text-align: center;
}

.state-box.error {
  color: #ff929d;
}

.state-box button {
  display: block;
  margin: 15px auto 0;
  padding: 9px 16px;
  border: 0;
  border-radius: 8px;
  background: #4776e6;
  color: white;
  cursor: pointer;
}

.toast {
  position: fixed;
  right: 25px;
  bottom: 25px;
  z-index: 110;
  max-width: 420px;
  padding: 16px 20px;
  border-radius: 10px;
  box-shadow: 0 8px 25px #0005;
}

.toast.success {
  background: #123d32;
  color: #5ee0ad;
}

.toast.failure {
  background: #48252b;
  color: #ff929d;
}

.enrolled-btn,
.enrolled-btn:hover {
  background: #16845b;
  cursor: not-allowed;
  opacity: 1;
}

.payment-label {
  display: block;
  margin: 18px 0 8px;
  color: #c5d2e5;
  text-align: left;
  font-size: 14px;
}

.payment-input {
  width: 100%;
  padding: 13px;
  border: 1px solid #465a78;
  border-radius: 9px;
  outline: none;
  background: #111d30;
  color: white;
  font-size: 16px;
}

.payment-input:focus {
  border-color: #4776e6;
}

.payment-error {
  color: #ff929d;
  font-size: 13px;
  line-height: 1.5;
}

@media (max-width: 850px) {
  .course-hero {
    grid-template-columns: 1fr;
    padding: 25px;
  }

  .price-card {
    max-width: 420px;
  }
}

@media (max-width: 550px) {
  .hero-content h1 {
    font-size: 28px;
  }

  .course-content,
  .curriculum-section,
  .events-section {
    padding: 20px;
  }

  .section-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .lesson-card {
    padding: 14px;
  }

  .modal-card {
    padding: 25px 20px;
  }

  .event-card {
    align-items: flex-start;
    padding: 14px;
  }

  .event-check {
    display: none;
  }
}
</style>
