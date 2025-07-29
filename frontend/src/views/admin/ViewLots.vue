<template>
  <div class="container">
    <!-- ✅ Header row with heading and navbar on same line -->
    <div class="header-row">
      <h2>View Parking Lots</h2>
      <div class="navbar">
        <a href="/">Home</a>
        <span>|</span>
        <a href="/admindashboard">Dashboard</a>
      </div>
    </div>

    <!-- ✅ Show "No parking lots" if none -->
    <div v-if="lots.length === 0">No parking lots available.</div>

    <!-- ✅ 2-column responsive grid -->
    <div class="lot-grid">
      <div v-for="lot in lots" :key="lot.id" class="lot-box">
        <div class="lot-info">
          <h2>{{ lot.landmark }} (ID: {{ lot.id }})</h2><br>
          <p><strong>Address:</strong> {{ lot.full_address }}</p>
          <p><strong>Pin Code:</strong> {{ lot.pin_code }}</p>
          <p><strong>Price per Hour:</strong> ₹{{ lot.price_per_hour }}</p>
          <p><strong>Total Spots:</strong> {{ lot.spots.length }}</p>
        </div>

        <div class="spots-grid">
          <button
            v-for="spot in lot.spots"
            :key="spot.spot_name"
            :class="['spot-box', spot.status === 'Occupied' ? 'occupied' : 'vacant']"
            @click="goToSpotDetails(spot.id)"
          >
            {{ spot.spot_name }}
          </button>
        </div>

        <div class="actions">
          <button @click="editLot(lot.id)">Edit</button>
          <button @click="deleteLot(lot.id)">Delete</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

export default {
  name: 'ViewLots',
  setup() {
    const lots = ref([])
    const router = useRouter()

    const fetchLots = async () => {
      try {
        const token = localStorage.getItem('token')
        const res = await axios.get('http://localhost:5000/lot', {
          headers: { Authorization: `Bearer ${token}` }
        })
        lots.value = res.data.lots || []
      } catch (err) {
        alert('Failed to fetch lots: ' + err.message)
      }
    }

    const editLot = (id) => {
      router.push(`/editlot/${id}`)
    }

    const deleteLot = async (id) => {
    const token = localStorage.getItem('token')
    const confirmDelete = confirm('Are you sure you want to delete this lot?')
    if (!confirmDelete) return

    try {
      await axios.delete(`http://localhost:5000/lot/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      fetchLots()
    } catch (err) {
      const message =
        err.response?.data?.message || 'Failed to delete lot. Please try again.'
      alert(message)
    }
  }

    const goToSpotDetails = (spotId) => {
      router.push({ name: 'spotdetails', params: { id: spotId } })
    }

    onMounted(fetchLots)
    return { lots, editLot, deleteLot, goToSpotDetails }
  }
}
</script>

<style scoped>

/* ✅ Header: title and navbar in a row */
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.navbar {
  font-size: 0.9rem;
}
.navbar a {
  margin: 0 0.1rem;
  color: #333;
}

/* ✅ Grid for lots */
.lot-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 1rem;
}
/* ✅ Lot box styling */
.lot-box {
  border: 2px solid #ccc;
  border-radius: 10px;
  padding: 1rem;
  background: #f9f9f9;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.lot-info p {
  margin: 4px 0;
}

.spots-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 1rem;
  margin-bottom: 0.5rem;
}

.spot-box {
  width: 42px;
  height: 42px;
  font-weight: bold;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.vacant {
  background-color: #4caf50;
}
.occupied {
  background-color: #f44336;
  cursor: not-allowed;
}

.actions {
  display: flex;
  gap: 10px;
  margin-top: 0.5rem;
  justify-content: flex-end;
}
</style>
