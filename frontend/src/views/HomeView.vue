<template>
  <div class="home-wrapper">
    <header class="hero">
      <h1>Smart Vehicle Parking</h1>
      <p class="tagline">Find, reserve, and manage parking lots with ease.</p>

      <div class="button-group">
        <router-link to="/login" class="btn">Login</router-link>
        <router-link to="/register" class="btn">Register</router-link>
      </div>
    </header>

    <section class="features">
      <h2>Why Choose Us?</h2>
      <ul>
        <li>✅ Book parking lots in advance</li>
        <li>✅ Track reservations easily</li>
        <li>✅ Simple & user-friendly experience</li>
      </ul>
      <p class="note">Login to get started and explore available parking spaces in your area.</p>
    </section>
  </div>
</template>

<script>
export default {
  name: 'HomeView'
}
</script>

<style scoped>
.home-wrapper {
  max-width: 800px;
  margin: 40px auto;
  padding: 1rem;
  font-family: Arial, sans-serif;
  color: #333;
}

.hero {
  text-align: center;
  margin-bottom: 2rem;
}

.hero h1 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.tagline {
  font-size: 1.1rem;
  margin-bottom: 1.5rem;
}

.button-group {
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.btn {
  padding: 0.6rem 1.2rem;
  background-color: #3498db;
  color: white;
  text-decoration: none;
  border-radius: 4px;
}

.btn:hover {
  background-color: #2980b9;
}

.features h2 {
  margin-bottom: 1rem;
  font-size: 1.4rem;
}

.features ul {
  list-style: none;
  padding: 0;
  line-height: 1.6;
}

.note {
  margin-top: 1.5rem;
  font-style: italic;
  color: #666;
}
</style>
