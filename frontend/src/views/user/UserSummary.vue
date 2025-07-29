<template>
  <div class="container mt-5">
    <div class="header-row">
      <h2 class="text-center mb-4">My Parking Summary</h2>
      <div class="navbar">
        <a href="/">Home</a>
        <span>|</span>
        <a href="/userdashboard">Dashboard</a>
      </div>
    </div>

    <div v-if="summary">
      <div class="row justify-content-center">
        <div class="col-md-6 mb-4">
          <canvas id="userBookingChart"></canvas>
        </div>
      </div>
    </div>
    <div v-else class="text-center">Loading summary data...</div>
  </div>
</template>

<script>
import Chart from 'chart.js/auto';

export default {
  data() {
    return {
      summary: null,
    };
  },
  async mounted() {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch('http://localhost:5000/user/summary', {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await res.json();

      if (
        res.ok &&
        Array.isArray(data.lots) &&
        Array.isArray(data.bookings)
      ) {
        this.summary = data;
        this.$nextTick(() => {
          this.renderBookingChart();
        });
      } else {
        console.error('Invalid user summary response:', data);
      }
    } catch (err) {
      console.error('Error fetching user summary:', err);
    }
  },
  methods: {
    renderBookingChart() {
      const ctx = document.getElementById('userBookingChart');
      if (!ctx || !this.summary) return;

      new Chart(ctx, {
        type: 'bar',
        data: {
          labels: this.summary.lots,
          datasets: [
            {
              label: 'My Bookings',
              data: this.summary.bookings,
              backgroundColor: '#007bff',
            },
          ],
        },
        options: {
          responsive: true,
          plugins: {
            title: {
              display: true,
              text: 'My Bookings Per Parking Lot',
            },
            legend: {
              display: false,
            },
          },
          scales: {
            y: {
              beginAtZero: true,
            },
          },
        },
      });
    },
  },
};
</script>

<style scoped>
canvas {
  max-width: 100%;
}
</style>
