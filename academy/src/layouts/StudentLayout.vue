<template>
  <div class="student-layout">
    <Sidebar />

    <div class="student-main">
      <AppHeader />

      <main class="student-content">
        <router-view />
      </main>

      <footer class="student-footer">
        © {{ currentYear }} DV Academy
      </footer>
    </div>
  </div>
</template>

<script>
import Sidebar from "../components/Sidebar.vue";
import AppHeader from "../components/AppHeader.vue";

export default {
  name: "StudentLayout",

  components: {
    Sidebar,
    AppHeader,
  },

  computed: {
    currentYear() {
      return new Date().getFullYear();
    },
  },
};
</script>

<style scoped>
.student-layout {
  display: flex;
  min-height: 100vh;
  background: #f5f7fb;
}

.student-main {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.student-content {
  flex: 1;
  min-width: 0;
  padding: 30px;
}

.student-footer {
  padding: 15px 30px;
  border-top: 1px solid #e8ebf1;
  background: #fff;
  color: #8791a3;
  font-size: 11px;
  text-align: center;
}

@media (max-width: 768px) {
  .student-content {
    padding: 18px;
  }

  .student-footer {
    padding: 13px;
  }
}
</style>
