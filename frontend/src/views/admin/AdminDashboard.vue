<template>
  <div class="admin-dashboard">
    <h2 class="dashboard-title">ADMIN DASHBOARD</h2>

    <div class="header-row">
      <p>Welcome, Admin!</p>
      <div class="nav-bar">
        <router-link to="/">Home</router-link>
        <span class="separator">|</span>
        <router-link to="/admin/summary">Summary</router-link>
        <span class="separator">|</span>
        <span class="logout-link" @click="logout">Logout</span>
      </div>
    </div>

    <div class="button-grid">
      <button @click="goTo('/addnewlot')">Add Parking Lot</button>
      <button @click="goToManageUsers">Manage Users</button>
      <button @click="goTo('/viewlots')">View Parking Lots</button>
      <button @click="goTo('/viewreservations')">View Reservations</button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()

const goTo = (path) => {
  router.push(path)
}

const logout = () => {
  localStorage.removeItem('token')
  router.push('/login')  // Redirect to login after clearing token
}

const goToManageUsers = () => {
  router.push('/manageusers')
}

</script>

<style scoped>
.admin-dashboard {
  max-width: 600px;
  margin: 2rem auto;
  padding: 1rem;
}

.dashboard-title {
  text-align: center;
  margin-bottom: 1.5rem;
}

.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.nav-bar {
  display: flex;
  align-items: center;
  gap: 0.05rem;
  font-size: 0.95rem;
}
.logout-link {
  cursor: pointer;
  color: #42b983;
}
.separator {
  color: #7146ff;
}

.button-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  margin-top: 1.5rem;
}

button {
  font-size: 1rem;
  cursor: pointer;
}
</style>
