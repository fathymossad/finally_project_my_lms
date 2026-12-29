
<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getQuiz, submitQuiz } from "@/api/learn";

const route = useRoute();
const router = useRouter();

const quiz = ref(null);
const answers = ref([]);

const loading = ref(true);
const submitting = ref(false);

const error = ref("");
const result = ref(null);

const allAnswered = computed(() => {
  return (
    quiz.value &&
    quiz.value.questions.length > 0 &&
    answers.value.length === quiz.value.questions.length &&
    answers.value.every((answer) => Number.isInteger(answer))
  );
});

const answeredCount = computed(() => {
  return answers.value.filter((answer) => answer !== null).length;
});

async function loadQuiz() {
  loading.value = true;
  error.value = "";
  result.value = null;
  quiz.value = null;
  answers.value = [];

  try {
    const response = await getQuiz(route.params.quiz);

    quiz.value = response.data.message;

    answers.value = Array(quiz.value.questions.length).fill(null);
  } catch (err) {
    error.value =
      err.response?.data?.message || "Unable to load this quiz.";
  } finally {
    loading.value = false;
  }
}

async function submitAnswers() {
  if (!allAnswered.value || submitting.value || result.value) return;

  submitting.value = true;
  error.value = "";

  try {
    const response = await submitQuiz(
      route.params.quiz,
      answers.value
    );

    result.value = response.data.message;
  } catch (err) {
    error.value =
      err.response?.data?.message || "Could not submit your answers.";
  } finally {
    submitting.value = false;
  }
}

function backToLessons() {
  router.push(`/learn/${route.params.course}`);
}

async function retryQuiz() {
  await loadQuiz();
}

watch(
  () => route.params.quiz,
  () => loadQuiz()
);

onMounted(loadQuiz);
</script>

<template>
  <div class="quiz-page">
    <header class="quiz-header">
      <button class="back-link" @click="backToLessons">
        ← Back to course
      </button>

      <span>DV Academy · Quiz</span>
    </header>

    <main class="quiz-container">
      <div v-if="loading" class="state-card">
        Loading quiz...
      </div>

      <div v-else-if="error && !quiz" class="state-card error">
        <p>{{ error }}</p>
        <button @click="loadQuiz">Try again</button>
      </div>

      <template v-else-if="quiz">
        <section class="quiz-intro">
          <span class="eyebrow">KNOWLEDGE CHECK</span>

          <h1>{{ quiz.title }}</h1>

          <p>
            Answer all questions, then submit your answers to see your result.
          </p>

          <div class="quiz-meta">
            <span>{{ quiz.questions.length }} Questions</span>
            <span>{{ quiz.attempts_left }} Attempts left</span>
            <span>Pass: {{ quiz.pass_percentage }}%</span>
          </div>
        </section>

        <div v-if="quiz.passed" class="result-card success">
          <div class="result-icon">✓</div>

          <h2>You have already passed this quiz!</h2>

          <p>Your successful attempt has been saved.</p>

          <button @click="backToLessons">
            Back to course
          </button>
        </div>

        <div
          v-else-if="quiz.attempts_left <= 0"
          class="result-card failure"
        >
          <div class="result-icon">!</div>

          <h2>No attempts remaining</h2>

          <p>
            You have used all available attempts for this quiz.
          </p>

          <button @click="backToLessons">
            Back to course
          </button>
        </div>

        <template v-else-if="!result">
          <section
            v-for="(question, questionIndex) in quiz.questions"
            :key="questionIndex"
            class="question-card"
          >
            <div class="question-number">
              QUESTION {{ questionIndex + 1 }}
            </div>

            <h2>{{ question.question }}</h2>

            <label
              v-for="(option, optionIndex) in question.options"
              :key="optionIndex"
              class="answer-option"
              :class="{
                selected: answers[questionIndex] === optionIndex
              }"
            >
              <input
                type="radio"
                :name="`question-${questionIndex}`"
                :value="optionIndex"
                v-model="answers[questionIndex]"
              />

              <span class="option-letter">
                {{ String.fromCharCode(65 + optionIndex) }}
              </span>

              <span>{{ option }}</span>
            </label>
          </section>

          <div v-if="error" class="inline-error">
            {{ error }}
          </div>

          <div class="submit-area">
            <span>
              {{ answeredCount }} / {{ quiz.questions.length }} answered
            </span>

            <button
              class="submit-button"
              :disabled="!allAnswered || submitting"
              @click="submitAnswers"
            >
              {{ submitting ? "Submitting..." : "Submit answers" }}
            </button>
          </div>
        </template>

        <section
          v-if="result"
          class="result-card"
          :class="result.passed ? 'success' : 'failure'"
        >
          <div class="result-icon">
            {{ result.passed ? "✓" : "!" }}
          </div>

          <h2>
            {{ result.passed ? "Quiz passed!" : "Not passed yet" }}
          </h2>

          <div class="score">
            {{ result.score }}%
          </div>

          <p>{{ result.message }}</p>

          <p>
            Correct answers:
            {{ result.correct_answers }} /
            {{ result.total_questions }}
          </p>

          <p>
            Attempts remaining: {{ result.attempts_left }}
          </p>

          <div class="result-actions">
            <button
              v-if="!result.passed && result.attempts_left > 0"
              class="retry-button"
              @click="retryQuiz"
            >
              Try again
            </button>

            <button
              class="back-button"
              @click="backToLessons"
            >
              Back to course
            </button>
          </div>
        </section>
      </template>
    </main>
  </div>
</template>

<style scoped>
.quiz-page {
  min-height: 100vh;
  background: #f5f7fb;
  color: #172033;
}

.quiz-header {
  min-height: 72px;
  padding: 16px 5%;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  border-bottom: 1px solid #e8ebf2;
}

.back-link {
  padding: 0;
  border: 0;
  background: transparent;
  color: #465bbd;
  text-decoration: none;
  font-weight: 700;
  cursor: pointer;
}

.quiz-header span {
  color: #7a8498;
  font-size: 14px;
}

.quiz-container {
  width: min(850px, 92%);
  margin: 38px auto;
  padding-bottom: 50px;
}

.quiz-intro {
  margin-bottom: 28px;
}

.eyebrow {
  color: #5368d5;
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 1.5px;
}

.quiz-intro h1 {
  margin: 12px 0;
  font-size: clamp(26px, 5vw, 36px);
}

.quiz-intro p {
  color: #7a8498;
  line-height: 1.7;
}

.quiz-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 20px;
}

.quiz-meta span {
  padding: 9px 13px;
  border-radius: 20px;
  background: #e9edfc;
  color: #465bbd;
  font-size: 13px;
  font-weight: 700;
}

.question-card,
.result-card,
.state-card {
  padding: 26px;
  margin-bottom: 20px;
  background: white;
  border: 1px solid #e8ebf2;
  border-radius: 16px;
}

.question-number {
  color: #5368d5;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 1px;
}

.question-card h2 {
  margin: 14px 0 22px;
  font-size: 19px;
  line-height: 1.6;
}

.answer-option {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px;
  margin-top: 10px;
  border: 1px solid #e6e9f0;
  border-radius: 11px;
  cursor: pointer;
  transition: 0.2s;
}

.answer-option:hover {
  border-color: #9ba8ed;
}

.answer-option.selected {
  border-color: #5368d5;
  background: #f0f2ff;
}

.answer-option input {
  accent-color: #5368d5;
}

.option-letter {
  width: 27px;
  height: 27px;
  flex: 0 0 27px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: #edf0f6;
  color: #59657c;
  font-size: 12px;
  font-weight: 800;
}

.submit-area {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  padding: 20px 0;
  color: #7a8498;
}

.submit-button,
.result-card button,
.state-card button {
  border: 0;
  border-radius: 10px;
  padding: 13px 22px;
  background: #5368d5;
  color: white;
  font-weight: 700;
  cursor: pointer;
}

.submit-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.inline-error,
.error {
  color: #b42318;
}

.inline-error {
  margin-top: 15px;
}

.result-card {
  text-align: center;
  padding: 36px 24px;
}

.result-card h2 {
  margin: 12px 0;
}

.result-card p {
  color: #68738a;
  line-height: 1.7;
}

.result-icon {
  width: 55px;
  height: 55px;
  display: grid;
  place-items: center;
  margin: 0 auto;
  border-radius: 50%;
  background: #e5f7ed;
  color: #16834b;
  font-size: 26px;
  font-weight: 800;
}

.success {
  border-color: #b7e5cb;
}

.failure {
  border-color: #f0c7c3;
}

.failure .result-icon {
  background: #fff0ee;
  color: #b42318;
}

.score {
  margin: 18px 0;
  color: #5368d5;
  font-size: 44px;
  font-weight: 800;
}

.result-actions {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 20px;
}

.retry-button {
  background: #5368d5 !important;
}

.back-button {
  background: #e9edfc !important;
  color: #465bbd !important;
}

.state-card {
  text-align: center;
  padding: 40px;
}

@media (max-width: 560px) {
  .quiz-container {
    margin-top: 24px;
  }

  .question-card {
    padding: 20px 16px;
  }

  .submit-area {
    align-items: stretch;
    flex-direction: column;
  }

  .submit-button {
    width: 100%;
  }
}
</style>
