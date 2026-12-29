
<template>
  <article class="course-card">
    <!-- Course Image / Icon -->
    <div class="course-image" :class="categoryClass">
      <span class="course-icon">{{ courseIcon }}</span>

      <span class="price-badge" :class="course.is_free ? 'free' : 'paid'">
        {{ course.is_free ? "FREE" : "PAID" }}
      </span>
    </div>

    <!-- Course Information -->
    <div class="course-content">
      <span class="course-category">
        {{ course.item_group }}
      </span>

      <h3 class="course-title">
        {{ course.item_name }}
      </h3>

      <p class="course-description">
        {{
          course.description ||
          "Explore this course and start learning new skills."
        }}
      </p>

      <div class="course-footer">
        <div class="course-price">
          <strong>{{ formattedPrice }}</strong>
          <span>{{ course.currency }}</span>
        </div>

        <router-link :to="`/courses/${course.item_code}`" class="details-btn">
          View Details
          <span>→</span>
        </router-link>
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed } from "vue";

const props = defineProps({
  course: {
    type: Object,
    required: true,
  },
});

const courseIcon = computed(() => {
  if (props.course.item_group === "Front-End") {
    return "</>";
  }

  if (props.course.item_group === "Data") {
    return "DB";
  }

  return "📚";
});

const categoryClass = computed(() => {
  return props.course.item_group === "Data" ? "data-course" : "frontend-course";
});

const formattedPrice = computed(() => {
  return new Intl.NumberFormat("en-EG").format(props.course.price || 0);
});
</script>

<style scoped>
.course-card {
  background: #172235;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  overflow: hidden;
  transition: 0.3s ease;
  display: flex;
  flex-direction: column;
}

.course-card:hover {
  transform: translateY(-6px);
  border-color: #6366f1;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.2);
}

.course-image {
  height: 170px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.frontend-course {
  background: linear-gradient(135deg, #263d69, #344b82);
}

.data-course {
  background: linear-gradient(135deg, #3c315e, #57417e);
}

.course-icon {
  font-size: 42px;
  font-weight: 800;
  color: #dbeafe;
}

.price-badge {
  position: absolute;
  top: 15px;
  right: 15px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
}

.price-badge.free {
  background: #064e3b;
  color: #6ee7b7;
}

.price-badge.paid {
  background: #713f12;
  color: #fcd34d;
}

.course-content {
  padding: 22px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.course-category {
  color: #818cf8;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 10px;
}

.course-title {
  color: #ffffff;
  font-size: 19px;
  margin: 0 0 12px;
  line-height: 1.5;
}

.course-description {
  color: #9ca8ba;
  font-size: 14px;
  line-height: 1.7;
  margin: 0 0 25px;
  min-height: 48px;
}

.course-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: auto;
}

.course-price {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.course-price strong {
  color: #ffffff;
  font-size: 17px;
}

.course-price span {
  color: #9ca8ba;
  font-size: 12px;
}

.details-btn {
  background: #6366f1;
  color: white;
  padding: 10px 13px;
  border-radius: 8px;
  text-decoration: none;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  transition: 0.2s;
}

.details-btn:hover {
  background: #4f46e5;
}

.details-btn span {
  margin-left: 5px;
}

@media (max-width: 480px) {
  .course-content {
    padding: 17px;
  }

  .course-footer {
    align-items: flex-start;
    flex-direction: column;
  }

  .details-btn {
    width: 100%;
    text-align: center;
  }
}
</style>
