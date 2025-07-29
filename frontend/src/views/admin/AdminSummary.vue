<template>
  <div class="container mt-5">
    <div class="header-row">
      <h2 class="text-center mb-4">Admin Summary</h2>
      <div class="navbar">
        <a href="/">Home</a>
        <span>|</span>
        <a href="/admindashboard">Dashboard</a>
      </div>
    </div>

    <div v-if="summary">
      <div class="row">
        <div class="col-md-6 mb-4">
          <canvas ref="spotChartCanvas"></canvas>
        </div>
        <div class="col-md-6 mb-4">
          <canvas ref="bookingChartCanvas"></canvas>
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
      const res = await fetch('http://localhost:5000/admin/summary', {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      const data = await res.json();

      if (
        res.ok &&
        data.occupied !== undefined &&
        data.vacant !== undefined &&
        Array.isArray(data.lots) &&
        Array.isArray(data.bookings_per_lot)
      ) {
        this.summary = data;

        this.$nextTick(() => {
          this.renderSpotChart();
          this.renderBookingChart();
        });
      } else {
        console.error('Invalid summary response:', data);
      }
    } catch (err) {
      console.error('Error fetching summary:', err);
    }
  },
  methods: {
    renderSpotChart() {
      const ctx = this.$refs.spotChartCanvas;
      if (!ctx || !this.summary) return;

      new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: ['Occupied', 'Vacant'],
          datasets: [
            {
              data: [this.summary.occupied, this.summary.vacant],
              backgroundColor: ['#dc3545', '#28a745'],
            },
          ],
        },
        options: {
          responsive: true,
          plugins: {
            title: {
              display: true,
              text: 'Parking Spot Status',
            },
          },
        },
      });
    },
    renderBookingChart() {
      const ctx = this.$refs.bookingChartCanvas;
      if (!ctx || !this.summary) return;

      new Chart(ctx, {
        type: 'bar',
        data: {
          labels: this.summary.lots,
          datasets: [
            {
              label: 'Bookings',
              data: this.summary.bookings_per_lot,
              backgroundColor: '#007bff',
            },
          ],
        },
        options: {
          responsive: true,
          plugins: {
            title: {
              display: true,
              text: 'Bookings Per Parking Lot',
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
