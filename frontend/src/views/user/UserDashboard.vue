<template>
  <div class="container">
    <div class="header-row">
      <h2 class="text-center">User Dashboard - Book a Parking Spot</h2>
      <div class="navbar">
        <a href="/">Home</a>
        <span>|</span>
        <a href="/user/summary">Summary</a>
      </div>
    </div>

    <div v-if="loading">Loading parking lots...</div>
    <div v-else-if="error">{{ error }}</div>

    <div v-for="lot in lots" :key="lot.id" class="lot-card">
      <h3>{{ lot.landmark }} (ID: {{ lot.id }})</h3>
      <p><strong>Address:</strong> {{ lot.full_address }}</p>
      <p><strong>Price/hour:</strong> ₹{{ lot.price_per_hour }}</p>

      <div class="spots-grid">
        <button
          v-for="spot in lot.spots"
          :key="spot.id"
          :class="['spot-box', spot.status === 'Occupied' ? 'occupied' : 'vacant']"
          :disabled="spot.status === 'Occupied'"
          @click="spot.status !== 'Occupied' && goToBookingPage(lot, spot)"
        >
          {{ spot.spot_name }}
        </button>
      </div>
    </div>

    <div class="reservation-history mt-5">
      <h3>Your Bookings</h3>
      <table class="user-table" v-if="reservations.length">
        <thead>
          <tr>
            <th>Location</th>
            <th>Spot</th>
            <th>Check-in</th>
            <th>Check-out</th>
            <th>Duration</th>
            <th>Cost</th>
            <th>Status</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in reservations" :key="r.id">
            <td>{{ r.location }}</td>
            <td>{{ r.spot_name }}</td>
            <td>{{ formatDate(r.check_in_time) }}</td>
            <td>{{ r.check_out_time ? formatDate(r.check_out_time) : '---' }}</td>
            <td>
              {{ r.check_out_time ? calculateDuration(r.check_in_time, r.check_out_time) : '---' }}
            </td>
            <td>
              {{ r.check_out_time ? '₹' + r.parking_cost.toFixed(0) : '---' }}
            </td>
            <td>{{ r.status }}</td>
            <td>
              <button
                v-if="r.status === 'Active'"
                @click="confirmRelease(r.id)"
                class="btn btn-danger btn-sm"
              >
                Release
              </button>
              <span v-else>-</span>
            </td>
          </tr>
        </tbody>
      </table>
      <p v-else>No bookings found.</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'

export default {
  name: 'UserDashboard',
  setup() {
    const lots = ref([])
    const reservations = ref([])
    const loading = ref(true)
    const error = ref('')
    const router = useRouter()
    const route = useRoute()

    const fetchLots = async () => {
      const token = localStorage.getItem('token')
      try {
        const res = await axios.get('http://localhost:5000/lot', {
          headers: { Authorization: `Bearer ${token}` }
        })
        lots.value = res.data.lots
      } catch (err) {
        error.value = 'Failed to load lots'
      }
    }

    const fetchReservations = async () => {
      const token = localStorage.getItem('token')
      try {
        const res = await axios.get('http://localhost:5000/reserved', {
          headers: { Authorization: `Bearer ${token}` }
        })
        reservations.value = res.data.reservations
      } catch (err) {
        console.error('Error fetching reservations:', err)
      }
    }

    const goToBookingPage = (lot, spot) => {
      router.push({
        path: '/bookspot',
        query: {
          lot_id: lot.id,
          landmark: lot.landmark,
          price: lot.price_per_hour,
          spot_id: spot.id,
          spot_name: spot.spot_name
        }
      })
    }

    const confirmRelease = async (reservationId) => {
      const confirm = window.confirm('Do you really want to release this parking spot?')
      if (confirm) {
        await releaseSpot(reservationId)
      }
    }

    const releaseSpot = async (reservationId) => {
      const token = localStorage.getItem('token')
      try {
        await axios.put(
          `http://localhost:5000/reserved/${reservationId}`,
          {},
          { headers: { Authorization: `Bearer ${token}` } }
        )
        alert('Spot released successfully.')
        fetchLots()
        fetchReservations()
      } catch (err) {
        alert('Release failed.')
      }
    }

    const formatDate = (datetime) => {
      return new Date(datetime).toLocaleString()
    }

    const calculateDuration = (checkin, checkout) => {
      const inTime = new Date(checkin)
      const outTime = new Date(checkout)
      const diffMs = outTime - inTime
      const hours = diffMs / (1000 * 60 * 60)
      return hours.toFixed(2) + ' hrs'
    }

    // Auto refresh when route changes (e.g., after booking)
    watch(
      () => route.fullPath,
      async () => {
        loading.value = true
        await fetchLots()
        await fetchReservations()
        loading.value = false
      }
    )

    onMounted(async () => {
      await fetchLots()
      await fetchReservations()
      loading.value = false
    })

    return {
      lots,
      reservations,
      loading,
      error,
      goToBookingPage,
      confirmRelease,
      formatDate,
      calculateDuration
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
.navbar {
  margin-bottom: 1rem;
}
.lot-card {
  border: 1px solid #ddd;
  padding: 1rem;
  border-radius: 10px;
  margin-bottom: 2rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}
.spots-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 1rem;
}
.spot-box {
  width: 45px;
  height: 45px;
  font-weight: bold;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}
.vacant {
  background-color: #4caf50;
}
.occupied {
  background-color: #f44336;
  cursor: not-allowed;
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
