<template>
  <footer class="footer">
    <div class="footer-container">
      <div class="footer-main">
        <div class="footer-brand">
          <router-link to="/" class="brand">
            <span class="brand-logo">DV</span>
            <span>Academy</span>
          </router-link>

          <p>
            Learn today. Build your future. Develop your skills and take your
            career to the next level.
          </p>
        </div>

        <div class="footer-column">
          <h3>Explore</h3>
          <router-link to="/">Home</router-link>
          <router-link to="/courses">Courses</router-link>
          <router-link to="/login">Login</router-link>
        </div>

        <div class="footer-column">
          <h3>Get in touch</h3>
          <p>Start your learning journey with us.</p>
          <a href="mailto:info@dvacademy.com">info@dvacademy.com</a>
        </div>
      </div>

      <div class="footer-bottom">
        <p>© {{ currentYear }} DV Academy. All rights reserved.</p>
        <p>Designed for learners.</p>
      </div>
    </div>
  </footer>
</template>

<script>
export default {
  name: "Footer",

  computed: {
    currentYear() {
      return new Date().getFullYear();
    },
  },
};
</script>

<style scoped>
.footer {
  margin-top: 70px;
  padding: 55px 25px 20px;
  background: #101827;
  color: #fff;
}

.footer-container {
  max-width: 1200px;
  margin: auto;
}

.footer-main {
  display: grid;
  grid-template-columns: 2fr 1fr 1.5fr;
  gap: 50px;
  padding-bottom: 40px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: #fff;
  font-size: 21px;
  font-weight: 800;
  text-decoration: none;
}

.brand-logo {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 11px;
  background: #6366f1;
  font-size: 15px;
}

.footer-brand p,
.footer-column p {
  max-width: 350px;
  margin-top: 17px;
  color: #9ca8ba;
  font-size: 14px;
  line-height: 1.8;
}

.footer-column {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 13px;
}

.footer-column h3 {
  margin: 0 0 7px;
  font-size: 16px;
}

.footer-column a {
  color: #9ca8ba;
  font-size: 14px;
  text-decoration: none;
  transition: color 0.2s;
}

.footer-column a:hover {
  color: #fff;
}

.footer-bottom {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  color: #7f8ba0;
  font-size: 13px;
}

.footer-bottom p {
  margin: 0;
}

@media (max-width: 700px) {
  .footer {
    padding: 40px 20px 20px;
  }

  .footer-main {
    grid-template-columns: 1fr;
    gap: 30px;
  }

  .footer-bottom {
    flex-direction: column;
  }
}
</style>
