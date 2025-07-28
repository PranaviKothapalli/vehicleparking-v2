<template>
  <div>
    <h2 style="text-align: center; margin-bottom: 20px;">Add New Parking Lot</h2>

    <form @submit.prevent="submitForm" class="form-container">
      <div class="form-group">
        <label>Landmark:</label>
        <input v-model="lot.landmark" type="text" required />
      </div>

      <div class="form-group">
        <label>Full Address:</label>
        <textarea v-model="lot.full_address" required></textarea>
      </div>

      <div class="form-group">
        <label>Pin Code:</label>
        <input v-model="lot.pin_code" type="text" required />
      </div>

      <div class="form-group">
        <label>Price per Hour:</label>
        <input v-model.number="lot.price_per_hour" type="number" required />
      </div>

      <div class="form-group">
        <label>Total Spots:</label>
        <input v-model.number="lot.total_spots" type="number" required />
      </div>

      <div class="form-actions">
        <button type="submit">Add</button>
        <button type="button" @click="cancelForm">Cancel</button>
      </div>
    </form>
  </div>
</template>

<script>
import axios from 'axios'
import { ref } from 'vue'
import { useRouter } from 'vue-router'

export default {
  name: 'AddNewLot',
  setup() {
    const router = useRouter()

    const lot = ref({
      landmark: '',
      full_address: '',
      pin_code: '',
      price_per_hour: 0,
      total_spots: 0
    })

    const submitForm = async () => {
      const token = localStorage.getItem('token')

      if (!token || token.split('.').length !== 3) {
        alert("You are not logged in. Please login again.")
        router.push('/login')
        return
      }

      try {
        await axios.post('http://localhost:5000/lot', lot.value, {
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        })

        alert("✅ New parking lot has been added.")
        router.push('/admindashboard')
      } catch (err) {
        const msg = err.response?.data?.msg || err.response?.data?.message || err.message
        alert(`❌ Error adding parking lot: ${msg}`)
      }
    }

    const cancelForm = () => {
      router.push('/admindashboard')
    }

    return { lot, submitForm, cancelForm }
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

input, textarea {
  flex: 1;
  padding: 6px;
  border-radius: 4px;
  border: 1px solid #ccc;
}

textarea {
  resize: vertical;
  min-height: 60px;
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

button[type="button"] {
  background-color: #757575;
}

button:hover {
  opacity: 0.9;
}
</style>
