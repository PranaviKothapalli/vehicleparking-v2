<template>
  <div class="container mt-4">
    <h2>Spot Details</h2>

    <div v-if="loading">Loading spot details...</div>
    <div v-else-if="error">{{ error }}</div>
    <div v-else>
      <p><strong>ID:</strong> {{ spot.id }}</p>
      <p><strong>Name:</strong> {{ spot.spot_name }}</p>
      <p><strong>Status:</strong> {{ spot.status }}</p>

      <button class="btn btn-danger me-2" @click="deleteSpot">Delete</button>
      <button class="btn btn-secondary" @click="goBack">Close</button>
    </div>
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

export default {
  name: 'SpotDetails',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const spot = ref({})
    const error = ref('')
    const loading = ref(true)

    const fetchSpot = async () => {
      const token = localStorage.getItem('token')
      try {
        const res = await axios.get(
          `http://localhost:5000/spot/${route.params.id}`, // ✅ fixed
          {
            headers: { Authorization: `Bearer ${token}` }
          }
        )
        spot.value = res.data.spot
      } catch (err) {
        error.value = 'Failed to fetch spot details.'
      } finally {
        loading.value = false
      }
    }

    const deleteSpot = async () => {
      const confirmDelete = confirm('Are you sure you want to delete this spot?')
      if (!confirmDelete) return
      const token = localStorage.getItem('token')
      try {
        await axios.delete(
          `http://localhost:5000/spot/${route.params.id}`, // ✅ fixed
          {
            headers: { Authorization: `Bearer ${token}` }
          }
        )
        alert('Spot deleted successfully.')
        router.push('/viewlots')

      } catch (err) {
        alert('Failed to delete spot.')
      }
    }

    const goBack = () => {
      router.go(-1)
    }

    onMounted(fetchSpot)
    return { spot, error, loading, deleteSpot, goBack }
  }
}
</script>

<style scoped>
.container {
  padding: 20px;
}
button {
  margin-top: 10px;
  padding: 10px 15px;
  font-weight: bold;
}
</style>
