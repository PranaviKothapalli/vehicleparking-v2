<template>
  <div class="container">
    <div class="header-row">
      <h2 class="text-center">All Reservations</h2>
      <div class="navbar">
        <a href="/">Home</a>
        <span>|</span>
        <a href="/admindashboard">Dashboard</a>
      </div>
    </div>

    <table v-if="reservations.length" class="admin-table">
      <thead>
        <tr>
          <th>User</th>
          <th>Email</th>
          <th>Lot ID</th>
          <th>Lot Name</th>
          <th>Spot</th>
          <th>Vehicle Number</th>
          <th>Check-in</th>
          <th>Check-out</th>
          <th>Status</th>
          <th>Cost (₹)</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in reservations" :key="r.id">
          <td>{{ r.user_name }}</td>
          <td>{{ r.user_email }}</td>
          <td>{{ r. lot_id }}</td>
          <td>{{ r.landmark }}</td>
          <td>{{ r.spot_name }}</td>
          <td>{{ r.vehicle_number }}</td>
          <td>{{ formatDate(r.check_in_time) }}</td>
          <td>{{ r.check_out_time ? formatDate(r.check_out_time) : '---' }}</td>
          <td>{{ r.active ? 'Active' : 'Completed' }}</td>
          <td>{{ r.parking_cost ?? '-' }}</td>
        </tr>
      </tbody>
    </table>

    <p v-else>No reservations found.</p>
  </div>
</template>

<script>
import axios from 'axios'
import { ref, onMounted } from 'vue'

export default {
  name: 'ViewReservations',
  setup() {
    const reservations = ref([])

    const fetchReservations = async () => {
      const token = localStorage.getItem('token')
      try {
        const res = await axios.get('http://localhost:5000/admindashboard', {
          headers: { Authorization: `Bearer ${token}` }
        })
        reservations.value = res.data.reservations
      } catch (err) {
        console.error('Error loading reservations', err)
      }
    }

    const formatDate = (dt) => {
      return new Date(dt).toLocaleString()
    }


    onMounted(() => {
      fetchReservations()
    })

    return {
      reservations,
      formatDate
    }
  }
}
</script>

<style scoped>
.container {
  padding: 2rem;
}
.text-center {
  text-align: center;
}
.admin-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 1.5rem;
}
.admin-table th,
.admin-table td {
  border: 1px solid #ccc;
  padding: 10px;
  text-align: left;
}
.admin-table th {
  background-color: #f0f0f0;
}
</style>
