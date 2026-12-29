
<template>
  <aside class="sidebar">
    <router-link to="/" class="brand">
      <span class="brand-icon">DV</span>

      <span class="brand-text">
        <strong>DV Academy</strong>
        <small>Student Portal</small>
      </span>
    </router-link>

    <div class="menu-title">MAIN MENU</div>

    <nav class="navigation">
      <router-link to="/student" class="nav-link" exact-active-class="active">
        <span class="nav-icon">⌂</span>
        <span>Dashboard</span>
      </router-link>

      <router-link
        to="/student/my-courses"
        class="nav-link"
        active-class="active"
      >
        <span class="nav-icon">▣</span>
        <span>My Courses</span>
      </router-link>

      <router-link
        to="/student/certificates"
        class="nav-link"
        active-class="active"
      >
        <span class="nav-icon">♧</span>
        <span>My Certificates</span>
      </router-link>

      <router-link to="/student/profile" class="nav-link" active-class="active">
        <span class="nav-icon">◎</span>
        <span>My Profile</span>
      </router-link>

      <router-link to="/courses" class="nav-link" active-class="active">
        <span class="nav-icon">⌕</span>
        <span>Explore Courses</span>
      </router-link>
    </nav>

    <div class="sidebar-bottom">
      <div class="help-card">
        <div class="help-icon">?</div>
        <strong>Need help?</strong>
        <p>Keep learning and contact our team if you need support.</p>
        <a href="mailto:info@dvacademy.com">Contact support →</a>
      </div>

      <div class="sidebar-version">DV Academy · Student Area</div>
    </div>
  </aside>
</template>

<script>
export default {
  name: "Sidebar",
};
</script>

<style scoped>
.sidebar {
  display: flex;
  flex: 0 0 250px;
  flex-direction: column;
  min-height: 100vh;
  padding: 25px 16px;
  background: #172033;
  color: #fff;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 8px 35px;
  color: #fff;
  text-decoration: none;
}

.brand-icon {
  display: grid;
  place-items: center;
  width: 43px;
  height: 43px;
  flex-shrink: 0;
  border-radius: 12px;
  background: linear-gradient(135deg, #818cf8, #4f46e5);
  font-weight: 800;
}

.brand-text {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.brand-text strong {
  font-size: 15px;
}

.brand-text small {
  color: #9ba8bd;
  font-size: 12px;
}

.menu-title {
  padding: 0 12px 12px;
  color: #8390a8;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 1.2px;
}

.navigation {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 13px 12px;
  border-radius: 9px;
  color: #b8c2d3;
  font-size: 14px;
  text-decoration: none;
  transition: 0.2s;
}

.nav-link:hover {
  background: #1d2d47;;
  color: #fff;
}

.nav-link.active {
  background: linear-gradient(90deg, #365be8, #3296df);
  color: #fff;
}

.nav-icon {
  width: 20px;
  text-align: center;
  font-size: 19px;
}

.sidebar-bottom {
  margin-top: auto;
  padding-top: 25px;
}

.help-card {
  padding: 16px;
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 12px;
  background: #26334b;
}

.help-icon {
  display: grid;
  place-items: center;
  width: 27px;
  height: 27px;
  margin-bottom: 12px;
  border-radius: 8px;
  background: #3d5290;
  font-weight: 700;
}

.help-card strong {
  font-size: 13px;
}

.help-card p {
  margin: 8px 0 12px;
  color: #aab6ca;
  font-size: 12px;
  line-height: 1.6;
}

.help-card a {
  color: #a5b4fc;
  font-size: 12px;
  text-decoration: none;
}

.sidebar-version {
  padding: 20px 5px 0;
  color: #78869e;
  font-size: 10px;
  text-align: center;
}

@media (max-width: 768px) {
  .sidebar {
    flex-basis: 205px;
    padding: 20px 10px;
  }

  .brand {
    gap: 8px;
    padding-left: 4px;
  }

  .brand-text strong {
    font-size: 13px;
  }

  .nav-link {
    gap: 8px;
    padding: 12px 8px;
    font-size: 12px;
  }
}

@media (max-width: 520px) {
  .sidebar {
    flex-basis: 66px;
    width: 66px;
    padding: 18px 8px;
  }

  .brand {
    justify-content: center;
    padding: 0 0 30px;
  }

  .brand-text,
  .menu-title,
  .nav-link span:last-child,
  .sidebar-bottom {
    display: none;
  }

  .nav-link {
    justify-content: center;
    padding: 13px 5px;
  }

  .nav-icon {
    font-size: 20px;
  }
}
</style>
