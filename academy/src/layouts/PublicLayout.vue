<template>
  <div class="public-layout">
    <Navbar />

    <main class="page-content">
      <router-view />
    </main>

    <Footer />
  </div>
</template>

<script>
import Navbar from "../components/Navbar.vue";
import Footer from "../components/Footer.vue";

export default {
  name: "PublicLayout",

  components: {
    Navbar,
    Footer,
  },
};
</script>

<style scoped>
.public-layout {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  width: 100%;
}

.page-content {
  flex: 1;
  width: 100%;
}
</style>
