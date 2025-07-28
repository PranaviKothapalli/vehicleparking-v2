<template>
  <div class="edit-lot">
    <h2>Edit Parking Lot</h2>

    <form @submit.prevent="updateLot">
      <div class="form-group">
        <label>Landmark</label>
        <input v-model="form.landmark" required />
      </div>

      <div class="form-group">
        <label>Full Address</label>
        <input v-model="form.full_address" required />
      </div>

      <div class="form-group">
        <label>Pin Code</label>
        <input v-model="form.pin_code" required />
      </div>

      <div class="form-group">
        <label>Price per Hour</label>
        <input type="number" v-model.number="form.price_per_hour" required />
      </div>

      <div class="form-group">
        <label>Total Spots</label>
        <input type="number" v-model.number="form.total_spots" required />
      </div>

      <div class="form-buttons">
        <button type="submit">Update Lot</button>
        <button type="button" @click="cancelEdit" class="cancel-btn">Cancel</button>
      </div>
    </form>
  </div>
</template>

<script>
import axios from 'axios'
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

export default {
  name: 'EditLot',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const form = ref({
      landmark: '',
      full_address: '',
      pin_code: '',
      price_per_hour: 0,
      total_spots: 0
    })

    const fetchLot = async () => {
      try {
        const lotId = route.params.id
        const token = localStorage.getItem('token')

        const res = await axios.get(`http://localhost:5000/lot/${lotId}`, {
          headers: { Authorization: `Bearer ${token}` }
        })

        const lot = res.data.lot
        form.value = {
          landmark: lot.landmark,
          full_address: lot.full_address,
          pin_code: lot.pin_code,
          price_per_hour: lot.price_per_hour,
          total_spots: lot.total_spots
        }
      } catch (err) {
        alert('❌ Failed to fetch lot details')
      }
    }

    const updateLot = async () => {
      try {
        const token = localStorage.getItem('token')
        const lotId = route.params.id

        await axios.put(`http://localhost:5000/lot/${lotId}`, form.value, {
          headers: {
            Authorization: `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        })

        alert('✅ Lot updated successfully')
        router.push('/viewlots')
      } catch (err) {
        const msg = err.response?.data?.message || err.message
        alert('❌ Update failed: ' + msg)
      }
    }

    const cancelEdit = () => {
      router.push('/viewlots')
    }

    onMounted(fetchLot)
    return { form, updateLot, cancelEdit }
  }
}
</script>

<style scoped>
.edit-lot {
  max-width: 500px;
  margin: 0 auto;
  padding: 1rem;
  background: #f8f8f8;
  border-radius: 10px;
  border: 1px solid #ddd;
}

.form-group {
  margin-bottom: 1rem;
}

label {
  display: block;
  margin-bottom: 0.3rem;
  font-weight: bold;
}

input {
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #ccc;
  border-radius: 4px;
}

.form-buttons {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
}

button {
  padding: 0.6rem 1.2rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

button[type="submit"] {
  background-color: #007bff;
  color: white;
}

.cancel-btn {
  background-color: #6c757d;
  color: white;
}
</style>
