<template>
  <div class="container mt-4">
    <div class="header-row">
      <h2>Registered Users</h2>
      <div class="navbar">
        <span class="logout-link" @click="logout">Logout</span>
        <span>|</span>
        <a href="/admindashboard">Dashboard</a>
      </div>
    </div>

    <div v-if="loading">Loading users...</div>
    <div v-else-if="error">{{ error }}</div>
    <div v-else>
      <table class="user-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Username</th>
            <th>Email</th>
            <th>Role</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.name }}</td>
            <td>{{ user.username }}</td>
            <td>{{ user.email }}</td>
            <td>{{ user.role }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

export default {
  name: 'ManageUsers',
  setup() {
    const users = ref([])
    const loading = ref(true)
    const error = ref('')
    const router = useRouter()  // ✅ Add this line

    const fetchUsers = async () => {
      const token = localStorage.getItem('token')
      try {
        const res = await axios.get('http://localhost:5000/manageusers', {
          headers: { Authorization: `Bearer ${token}` }
        })
        users.value = res.data.users
      } catch (err) {
        console.error(err)
        error.value = 'Failed to fetch users.'
      } finally {
        loading.value = false
      }
    }

    const logout = () => {
      localStorage.removeItem('token')
      router.push('/login')  // ✅ Now this works
    }

    onMounted(fetchUsers)
    return { users, loading, error, logout }  // ✅ Make sure logout is returned
  }
}
</script>

<style scoped>
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.navbar a {
  margin: 0 5px;
  text-decoration: none;
  color: #007bff;
}

.navbar a:hover {
  text-decoration: underline;
}
.logout-link {
  cursor: pointer;
}

.user-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1.5rem;
}

.user-table th,
.user-table td {
  border: 1px solid #ddd;
  padding: 12px;
  text-align: left;
}

.user-table th {
  background-color: #f2f2f2;
}
</style>
