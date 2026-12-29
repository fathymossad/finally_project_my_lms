
<template>
  <header class="app-header">
    <div class="header-title">
      <span class="header-label">LEARNING SPACE</span>
      <h2>Student Portal</h2>
      <p>Welcome back, {{ studentName }}. Keep up the great work!</p>
    </div>

    <div class="header-actions">
      <div class="user-info">
        <div class="user-avatar">
          <img v-if="userImage" :src="userImage" alt="Student photo" />
          <span v-else>{{ userInitial }}</span>
        </div>

        <div class="user-details">
          <strong>{{ studentName }}</strong>
          <small>Student</small>
        </div>
      </div>

      <button class="logout-btn" @click="logout" :disabled="loggingOut">
        <span>{{ loggingOut ? "Logging out..." : "Logout" }}</span>
        <span v-if="!loggingOut">↗</span>
      </button>
    </div>
  </header>
</template>

<script>
import { inject } from "vue";
import { useRouter } from "vue-router";
import { getSessionInfo } from "@/api/session";

export default {
  name: "AppHeader",

  setup() {
    const auth = inject("$auth");
    const router = useRouter();

    return { auth, router };
  },

  data() {
    return {
      studentName: "Student",
      userImage: "",
      loggingOut: false,
    };
  },

  computed: {
    userInitial() {
      return this.studentName?.trim()?.charAt(0)?.toUpperCase() || "S";
    },
  },

  async mounted() {
    await this.loadStudentInfo();
  },

  methods: {
    async loadStudentInfo() {
      try {
        const response = await getSessionInfo();
        const session = response.data.message;

        if (session?.logged_in) {
          this.studentName = session.full_name || session.user || "Student";
          this.userImage = session.user_image || "";
        }
      } catch (error) {
        console.error("Could not load student information:", error);
      }
    },

    async logout() {
      if (this.loggingOut) return;

      this.loggingOut = true;

      try {
        await this.auth.logout();

        await this.router.replace({ name: "Login" });
      } catch (error) {
        console.error("Logout error:", error);
      } finally {
        this.loggingOut = false;
      }
    },
  },
};
</script>

<style scoped>
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  min-height: 88px;
  padding: 17px 30px;
  border-bottom: 1px solid #e8ebf1;
  background: #fff;
}

.header-label {
  color: #6366f1;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.3px;
}

.header-title h2 {
  margin: 5px 0;
  color: #172033;
  font-size: 19px;
}

.header-title p {
  margin: 0;
  color: #8791a3;
  font-size: 12px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 22px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  overflow: hidden;
  border-radius: 50%;
  background: #e7edff;
  color: #3458bb;
  font-size: 17px;
  font-weight: 800;
}

.user-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.user-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.user-details strong {
  color: #26334b;
  font-size: 13px;
}

.user-details small {
  color: #8791a3;
  font-size: 11px;
}

.logout-btn {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 10px 14px;
  border: 1px solid #fee2e2;
  border-radius: 8px;
  background: #fff5f5;
  color: #dc4444;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: 0.2s;
}

.logout-btn:hover {
  background: #fee2e2;
}

.logout-btn:disabled {
  cursor: wait;
  opacity: 0.7;
}

@media (max-width: 650px) {
  .app-header {
    align-items: flex-start;
    padding: 15px;
  }

  .header-title h2 {
    font-size: 16px;
  }

  .header-title p {
    max-width: 180px;
    line-height: 1.5;
  }

  .header-actions {
    gap: 10px;
  }

  .user-details {
    display: none;
  }

  .logout-btn {
    padding: 9px;
  }
}
</style>
