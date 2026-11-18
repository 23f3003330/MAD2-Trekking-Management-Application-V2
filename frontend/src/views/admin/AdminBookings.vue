<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { errorMsg } from '../../api'

const bookings = ref([])
const error = ref('')
const statusFilter = ref('')

onMounted(async () => {
  try {
    const res = await api.get('/admin/bookings')
    bookings.value = res.data.bookings
  } catch (err) {
    error.value = errorMsg(err)
  }
})

// filter frontend pe hi kar diya, data already aa chuka hai
const shown = computed(() => {
  if (!statusFilter.value) return bookings.value
  return bookings.value.filter((b) => b.status === statusFilter.value)
})

// status ke hisaab se badge ka colour
function badge(status) {
  if (status === 'booked') return 'bg-primary'
  if (status === 'completed') return 'bg-success'
  return 'bg-danger'
}
</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="fw-bold mb-0">All Bookings / Trekking History</h4>
      <select v-model="statusFilter" class="form-select w-auto">
        <option value="">all status</option>
        <option value="booked">booked</option>
        <option value="completed">completed</option>
        <option value="cancelled">cancelled</option>
      </select>
    </div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>#</th><th>Trekker</th><th>Trek</th><th>Trek Date</th><th>Booked On</th>
              <th>Booking Status</th><th>Payment</th><th>Trek Status</th><th>Completed On</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="b in shown" :key="b.id">
              <td>{{ b.id }}</td>
              <td>{{ b.user_name }}</td>
              <td class="fw-semibold">{{ b.trek_name }}</td>
              <td>{{ b.start_date }}</td>
              <td>{{ b.booking_date }}</td>
              <td><span class="badge" :class="badge(b.status)">{{ b.status }}</span></td>
              <td>{{ b.payment_status }}</td>
              <td><span class="badge bg-secondary">{{ b.trek_status }}</span></td>
              <td>{{ b.completed_on || '-' }}</td>
            </tr>
            <tr v-if="shown.length === 0">
              <td colspan="9" class="text-center text-secondary">no bookings found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
