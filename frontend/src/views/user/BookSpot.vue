<template>
  <div>
    <h2 style="text-align: center; margin-bottom: 20px;">Book Parking Spot</h2>

    <div class="form-container">
      <!-- Spot Details -->
      <div class="form-group">
        <label>Lot ID:</label>
        <div class="readonly-field">{{ lotId }}</div>
      </div>

      <div class="form-group">
        <label>Landmark:</label>
        <div class="readonly-field">{{ landmark }}</div>
      </div>

      <div class="form-group">
        <label>Spot ID:</label>
        <div class="readonly-field">{{ spotId }}</div>
      </div>

      <div class="form-group">
        <label>Spot Name:</label>
        <div class="readonly-field">{{ spotName }}</div>
      </div>

      <div class="form-group">
        <label>Price/Hour:</label>
        <div class="readonly-field">₹{{ price }}</div>
      </div>

      <!-- Vehicle Input -->
      <div class="form-group">
        <label>Vehicle Number:</label>
        <input
          v-model="vehicleNumber"
          type="text"
          placeholder="Enter your vehicle number"
          required
        />
      </div>

      <!-- Action Buttons -->
      <div class="form-actions">
        <button @click="submitBooking" type="button">Book Spot</button>
        <button @click="cancelBooking" type="button">Cancel</button>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

export default {
  name: 'BookSpot',
  setup() {
    const route = useRoute()
    const router = useRouter()

    const spotId = parseInt(route.query.spot_id)
    const spotName = route.query.spot_name
    const lotId = parseInt(route.query.lot_id)
    const landmark = route.query.landmark
    const price = parseFloat(route.query.price)
    const userId = parseInt(localStorage.getItem('user_id'))

    const vehicleNumber = ref('')

    const submitBooking = async () => {
      const token = localStorage.getItem('token')

      if (!token) {
        alert('You are not logged in. Please login first.')
        return
      }

      if (!vehicleNumber.value || vehicleNumber.value.trim() === '') {
        alert('Please enter your vehicle number.')
        return
      }

      try {
        const payload = {
          user_id: userId,
          lot_id: lotId,
          spot_id: spotId,
          vehicle_number: vehicleNumber.value.trim()
        }

        console.log("Sending booking payload:", payload)

        const response = await axios.post(
          'http://localhost:5000/reserved',
          payload,
          {
            headers: {
              Authorization: `Bearer ${token}`
            }
          }
        )

        alert('Booking successful!')
        router.push('/userdashboard')
      } catch (error) {
        console.error('Booking failed:', error.response?.data || error.message)
        alert('Booking failed: ' + (error.response?.data?.message || error.message))
      }
    }

    const cancelBooking = () => {
      router.push('/userdashboard')
    }

    return {
      lotId,
      landmark,
      spotId,
      spotName,
      price,
      vehicleNumber,
      submitBooking,
      cancelBooking
    }
  }
}
</script>

<style scoped>
.form-container {
  max-width: 500px;
  margin: 0 auto;
  padding: 1rem;
  border: 2px solid #ddd;
  border-radius: 10px;
  background-color: #f9f9f9;
}

.form-group {
  margin-bottom: 15px;
  display: flex;
  align-items: center;
}

label {
  width: 130px;
  font-weight: bold;
}

input {
  flex: 1;
  padding: 6px;
  border-radius: 4px;
  border: 1px solid #ccc;
}

.readonly-field {
  flex: 1;
  padding: 6px;
  background-color: #eaeaea;
  border-radius: 4px;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

button {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  background-color: #1976d2;
  color: #fff;
  cursor: pointer;
}

button[type="button"]:last-child {
  background-color: #757575;
}

button:hover {
  opacity: 0.9;
}
</style>
