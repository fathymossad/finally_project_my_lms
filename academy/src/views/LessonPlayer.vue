
<script setup>
import { ref, computed, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { marked } from "marked";
import DOMPurify from "dompurify";
import { getCourseOutline, getLesson, markLessonComplete } from "@/api/learn";

const route = useRoute();
const router = useRouter();

const outline = ref(null);
const lesson = ref(null);

const loading = ref(true);
const error = ref("");
const success = ref("");
const saving = ref(false);

let requestId = 0;

const course = computed(() => route.params.course);
const lessonId = computed(() => route.params.lesson);

const progressPercent = computed(() => {
  const value = Number(outline.value?.progress_percent || 0);
  return Math.min(100, Math.max(0, value));
});

const currentLessonDone = computed(() => {
  if (!lesson.value || !outline.value) return false;

  return (outline.value.lessons || []).some(
    (item) => item.name === lesson.value.name && item.completed
  );
});

const renderedContent = computed(() => {
  if (!lesson.value?.content) return "";

  const html = marked.parse(lesson.value.content, {
    breaks: true,
    gfm: true,
  });

  return DOMPurify.sanitize(html);
});

function getErrorMessage(err, fallback) {
  const data = err.response?.data;

  if (data?._server_messages) {
    try {
      const messages = JSON.parse(data._server_messages);
      const firstMessage = JSON.parse(messages[0]);
      return firstMessage.message || fallback;
    } catch {
      // Use the regular error message below.
    }
  }

  return data?.message || err.message || fallback;
}

async function loadPage() {
  const currentRequest = ++requestId;

  loading.value = true;
  error.value = "";
  success.value = "";
  lesson.value = null;

  try {
    const outlineResponse = await getCourseOutline(course.value);

    if (currentRequest !== requestId) return;

    outline.value = outlineResponse.data.message || {};
    outline.value.lessons = outline.value.lessons || [];
    outline.value.quizzes = outline.value.quizzes || [];

    const selectedLesson =
      lessonId.value ||
      outline.value.lessons.find((item) => !item.completed)?.name ||
      outline.value.lessons[0]?.name;

    if (!selectedLesson) return;

    const lessonResponse = await getLesson(selectedLesson);

    if (currentRequest !== requestId) return;

    lesson.value = lessonResponse.data.message || null;
  } catch (err) {
    if (currentRequest !== requestId) return;

    error.value = getErrorMessage(
      err,
      "Unable to load this lesson. Please try again."
    );
  } finally {
    if (currentRequest === requestId) {
      loading.value = false;
    }
  }
}

async function completeLesson() {
  if (!lesson.value || saving.value || currentLessonDone.value) return;

  saving.value = true;
  error.value = "";
  success.value = "";

  try {
    await markLessonComplete(lesson.value.name);

    const outlineResponse = await getCourseOutline(course.value);
    outline.value = outlineResponse.data.message || {};
    outline.value.lessons = outline.value.lessons || [];
    outline.value.quizzes = outline.value.quizzes || [];

    success.value = "Lesson completed successfully!";
  } catch (err) {
    error.value = getErrorMessage(err, "Could not save your progress.");
  } finally {
    saving.value = false;
  }
}

function openLesson(name) {
  if (!name || name === lesson.value?.name) return;

  router.push({
    name: "LessonPlayer",
    params: {
      course: course.value,
      lesson: name,
    },
  });
}

function openQuiz(name) {
  if (!name) return;

  router.push({
    name: "Quiz",
    params: {
      course: course.value,
      quiz: name,
    },
  });
}

watch(() => [route.params.course, route.params.lesson], loadPage, {
  immediate: true,
});
</script>

<template>
  <div class="lesson-page">
    <header class="lesson-topbar">
      <RouterLink to="/student/my-courses" class="back-link">
        ← My Learning
      </RouterLink>

      <div v-if="outline" class="top-progress">
        <span>
          {{ outline.completed_lessons || 0 }} /
          {{ outline.total_lessons || 0 }} lessons
        </span>

        <div class="progress-track">
          <div
            class="progress-fill"
            :style="{ width: `${progressPercent}%` }"
          ></div>
        </div>
      </div>
    </header>

    <div v-if="loading" class="state-message">Loading lesson...</div>

    <div v-else-if="error" class="state-message error">
      <p>{{ error }}</p>
      <button @click="loadPage">Try again</button>
    </div>

    <div v-else-if="lesson && outline" class="lesson-layout">
      <main class="lesson-content">
        <div class="lesson-heading">
          <span class="eyebrow">COURSE LESSON</span>
          <h1>{{ lesson.title }}</h1>
          <p>Work through this lesson, then mark it as complete.</p>
        </div>

        <p v-if="success" class="success-message">
          {{ success }}
        </p>

        <article
          class="lesson-article markdown-content"
          v-html="renderedContent"
        ></article>

        <div class="lesson-actions">
          <button
            v-if="lesson.previous"
            class="secondary-button"
            @click="openLesson(lesson.previous.name)"
          >
            ← Previous lesson
          </button>

          <button
            class="complete-button"
            :disabled="saving || currentLessonDone"
            @click="completeLesson"
          >
            {{
              saving
                ? "Saving..."
                : currentLessonDone
                ? "✓ Completed"
                : "Mark as complete"
            }}
          </button>

          <button
            v-if="lesson.next"
            class="secondary-button"
            @click="openLesson(lesson.next.name)"
          >
            Next lesson →
          </button>
        </div>
      </main>

      <aside class="lesson-sidebar">
        <h2>Course content</h2>

        <div class="sidebar-progress">
          <strong>{{ progressPercent }}%</strong>
          <span>Course progress</span>
        </div>

        <div v-if="outline.lessons.length">
          <button
            v-for="(item, index) in outline.lessons"
            :key="item.name"
            class="lesson-item"
            :class="{ active: item.name === lesson.name }"
            @click="openLesson(item.name)"
          >
            <span class="lesson-number">
              {{ item.completed ? "✓" : index + 1 }}
            </span>

            <span class="lesson-title">{{ item.title }}</span>
          </button>
        </div>

        <p v-else class="empty-sidebar">No lessons available.</p>

        <div v-if="outline.quizzes.length" class="quiz-list">
          <h3>Quizzes</h3>

          <button
            v-for="quiz in outline.quizzes"
            :key="quiz.name"
            class="quiz-item"
            @click="openQuiz(quiz.name)"
          >
            {{ quiz.completed ? "✓" : "○" }}
            {{ quiz.title }}
          </button>
        </div>
      </aside>
    </div>

    <div v-else class="state-message">
      No lessons are available in this course yet.
    </div>
  </div>
</template>

<style scoped>
.lesson-page {
  min-height: 100vh;
  background: #f5f7fb;
  color: #172033;
}

.lesson-topbar {
  min-height: 76px;
  padding: 16px 5%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  background: #fff;
  border-bottom: 1px solid #e8ebf2;
}

.back-link {
  color: #3346a8;
  font-weight: 700;
  text-decoration: none;
}

.top-progress {
  width: min(280px, 45%);
  display: grid;
  gap: 8px;
  color: #68738a;
  font-size: 13px;
}

.progress-track {
  height: 7px;
  overflow: hidden;
  background: #e8ebf2;
  border-radius: 20px;
}

.progress-fill {
  height: 100%;
  background: #5368d5;
  border-radius: inherit;
  transition: width 0.25s ease;
}

.lesson-layout {
  width: min(1400px, 92%);
  margin: 36px auto;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 330px;
  gap: 28px;
  align-items: start;
}

.lesson-content,
.lesson-sidebar {
  background: #fff;
  border: 1px solid #e8ebf2;
  border-radius: 18px;
}

.lesson-content {
  padding: 40px;
  min-height: 520px;
}

.eyebrow {
  color: #5368d5;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 1.5px;
}

.lesson-heading h1 {
  margin: 12px 0;
  font-size: clamp(26px, 4vw, 38px);
}

.lesson-heading p {
  color: #7a8498;
}

.lesson-article {
  margin-top: 32px;
  color: #3e485c;
  line-height: 1.9;
  overflow-wrap: anywhere;
}

/* Markdown formatting */
.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3) {
  color: #172033;
  line-height: 1.4;
  margin: 28px 0 14px;
}

.markdown-content :deep(p) {
  margin: 0 0 18px;
}

.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  padding-left: 28px;
  margin: 12px 0 22px;
}

.markdown-content :deep(li) {
  margin-bottom: 8px;
}

.markdown-content :deep(blockquote) {
  margin: 20px 0;
  padding: 14px 20px;
  border-left: 4px solid #5368d5;
  background: #f4f6fc;
  border-radius: 0 10px 10px 0;
}

.markdown-content :deep(code) {
  padding: 3px 7px;
  background: #eef1f7;
  border-radius: 5px;
  font-family: monospace;
}

.markdown-content :deep(pre) {
  padding: 18px;
  overflow-x: auto;
  background: #172033;
  color: #f5f7fb;
  border-radius: 12px;
  line-height: 1.6;
}

.markdown-content :deep(pre code) {
  padding: 0;
  background: transparent;
  color: inherit;
}

.markdown-content :deep(a) {
  color: #4359c4;
  text-decoration: underline;
}

.markdown-content :deep(img) {
  max-width: 100%;
  height: auto;
  border-radius: 12px;
}

.markdown-content :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 20px 0;
}

.markdown-content :deep(th),
.markdown-content :deep(td) {
  padding: 10px 12px;
  border: 1px solid #e1e5ed;
  text-align: left;
}

.markdown-content :deep(th) {
  background: #f4f6fc;
}

.success-message {
  margin-top: 20px;
  padding: 13px 16px;
  border-radius: 9px;
  background: #e9f8ef;
  color: #16834a;
  font-size: 14px;
}

.lesson-actions {
  margin-top: 42px;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 12px;
}

.lesson-actions button,
.error button {
  border: 0;
  border-radius: 10px;
  padding: 12px 18px;
  font-weight: 700;
  cursor: pointer;
}

.secondary-button {
  background: #eef1fa;
  color: #394b9d;
}

.complete-button {
  background: #5368d5;
  color: #fff;
}

.complete-button:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.lesson-sidebar {
  padding: 24px 18px;
}

.lesson-sidebar h2 {
  margin: 0 0 20px;
  font-size: 19px;
}

.sidebar-progress {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px;
  margin-bottom: 18px;
  background: #f4f6fc;
  border-radius: 12px;
}

.sidebar-progress strong {
  color: #5368d5;
  font-size: 24px;
}

.sidebar-progress span {
  color: #748097;
  font-size: 13px;
}

.lesson-item {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 13px 10px;
  border: 0;
  border-radius: 10px;
  background: transparent;
  text-align: left;
  cursor: pointer;
  color: #536075;
}

.lesson-item.active {
  background: #eef1ff;
  color: #394b9d;
}

.lesson-number {
  width: 27px;
  height: 27px;
  flex: 0 0 27px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: #edf0f6;
  font-size: 12px;
  font-weight: 800;
}

.lesson-title {
  font-size: 13px;
}

.empty-sidebar {
  color: #7a8498;
  font-size: 13px;
}

.quiz-list {
  margin-top: 24px;
  padding-top: 18px;
  border-top: 1px solid #e8ebf2;
}

.quiz-list h3 {
  font-size: 15px;
}

.quiz-item {
  width: 100%;
  display: block;
  padding: 10px;
  margin-bottom: 8px;
  border: 0;
  background: #f4f6fc;
  border-radius: 8px;
  text-align: left;
  cursor: pointer;
}

.state-message {
  width: min(600px, 90%);
  margin: 80px auto;
  padding: 30px;
  background: #fff;
  border-radius: 14px;
  text-align: center;
}

.error {
  color: #b42318;
}

@media (max-width: 850px) {
  .lesson-layout {
    grid-template-columns: 1fr;
  }

  .lesson-content {
    padding: 25px;
  }
}

@media (max-width: 520px) {
  .lesson-topbar {
    align-items: flex-start;
    flex-direction: column;
  }

  .top-progress {
    width: 100%;
  }

  .lesson-actions {
    flex-direction: column;
  }

  .lesson-actions button {
    width: 100%;
  }
}
</style>
