<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMsg } from '../../api'

const counts = ref({})
const report = ref([])
const statusCount = ref({})
const error = ref('')

async function loadStats() {
  try {
    const res = await api.get('/admin/stats')
    counts.value = res.data.counts
    report.value = res.data.trek_report
    statusCount.value = res.data.status_count
  } catch (err) {
    error.value = errorMsg(err)
  }
}

// page khulte hi data le aao
onMounted(loadStats)
</script>

<template>
  <div class="container py-4">
    <h4 class="fw-bold mb-3">Admin Dashboard</h4>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- 4 count cards -->
    <div class="row g-3 mb-4">
      <div class="col-6 col-md-3">
        <div class="card shadow-sm text-center p-3">
          <i class="bi bi-signpost-2 fs-3 text-success"></i>
          <h3 class="fw-bold mb-0">{{ counts.treks }}</h3>
          <small class="text-secondary">Treks</small>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card shadow-sm text-center p-3">
          <i class="bi bi-people fs-3 text-primary"></i>
          <h3 class="fw-bold mb-0">{{ counts.users }}</h3>
          <small class="text-secondary">Trekkers</small>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card shadow-sm text-center p-3">
          <i class="bi bi-person-badge fs-3 text-warning"></i>
          <h3 class="fw-bold mb-0">{{ counts.staff }}</h3>
          <small class="text-secondary">Staff</small>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card shadow-sm text-center p-3">
          <i class="bi bi-journal-check fs-3 text-danger"></i>
          <h3 class="fw-bold mb-0">{{ counts.bookings }}</h3>
          <small class="text-secondary">Bookings</small>
        </div>
      </div>
    </div>

    <div class="row g-3">
      <!-- trek wise report -->
      <div class="col-md-8">
        <div class="card shadow-sm">
          <div class="card-header bg-white fw-semibold">Trek report (most popular first)</div>
          <div class="card-body p-0">
            <table class="table table-hover mb-0">
              <thead class="table-light">
                <tr>
                  <th>#</th><th>Trek</th><th>Status</th>
                  <th>Booked</th><th>Completed</th><th>Cancelled</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="t in report" :key="t.id">
                  <td>{{ t.id }}</td>
                  <td>{{ t.name }}</td>
                  <td><span class="badge bg-secondary">{{ t.status }}</span></td>
                  <td>{{ t.booked }}</td>
                  <td>{{ t.completed }}</td>
                  <td>{{ t.cancelled }}</td>
                </tr>
                <tr v-if="report.length === 0">
                  <td colspan="6" class="text-center text-secondary">no treks yet</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- status wise count -->
      <div class="col-md-4">
        <div class="card shadow-sm">
          <div class="card-header bg-white fw-semibold">Treks by status</div>
          <ul class="list-group list-group-flush">
            <li v-for="(num, status) in statusCount" :key="status"
                class="list-group-item d-flex justify-content-between">
              {{ status }} <span class="fw-bold">{{ num }}</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>
