<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { errorMsg } from '../../api'

const bookings = ref([])
const msg = ref('')
const error = ref('')

async function loadBookings() {
  try {
    const res = await api.get('/user/bookings')
    bookings.value = res.data.bookings
  } catch (err) {
    error.value = errorMsg(err)
  }
}

// abhi wali bookings (booked) aur purani (completed / cancelled) alag alag
const current = computed(() => bookings.value.filter((b) => b.status === 'booked'))
const history = computed(() => bookings.value.filter((b) => b.status !== 'booked'))

async function cancelBooking(b) {
  if (!confirm('cancel booking for ' + b.trek_name + '?')) return
  msg.value = ''
  error.value = ''
  try {
    const res = await api.put('/user/bookings/' + b.id + '/cancel')
    msg.value = res.data.message
    loadBookings()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

// csv export
const exporting = ref(false)
const exportFile = ref('')

async function startExport() {
  msg.value = ''
  error.value = ''
  exportFile.value = ''
  try {
    const res = await api.post('/user/export')
    exporting.value = true
    msg.value = res.data.message
    const taskId = res.data.task_id

    // har 2 sec me check karo task complete hua ya nahi
    const timer = setInterval(async () => {
      try {
        const st = await api.get('/user/export/' + taskId)
        if (st.data.ready) {
          clearInterval(timer)
          exporting.value = false
          exportFile.value = st.data.file_name
          msg.value = 'export ready! file is also sent to your email'
        }
      } catch (err) {
        clearInterval(timer)
        exporting.value = false
        error.value = errorMsg(err)
      }
    }, 2000)
  } catch (err) {
    error.value = errorMsg(err)
  }
}

// token ke saath file lani padti hai, isliye seedha link nahi diya
async function downloadFile() {
  const res = await api.get('/user/export/download/' + exportFile.value, { responseType: 'blob' })
  const url = URL.createObjectURL(res.data)
  const a = document.createElement('a')
  a.href = url
  a.download = exportFile.value
  a.click()
  URL.revokeObjectURL(url)
}

function badge(status) {
  if (status === 'booked') return 'bg-primary'
  if (status === 'completed') return 'bg-success'
  return 'bg-danger'
}

onMounted(loadBookings)
</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="fw-bold mb-0">My Bookings</h4>
      <button class="btn btn-outline-success" :disabled="exporting" @click="startExport">
        <span v-if="exporting" class="spinner-border spinner-border-sm me-1"></span>
        <i v-else class="bi bi-download me-1"></i>Export CSV
      </button>
    </div>
    <div v-if="msg" class="alert alert-success py-2">
      {{ msg }}
      <button v-if="exportFile" class="btn btn-sm btn-success ms-2" @click="downloadFile">Download</button>
    </div>
    <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>

    <!-- current bookings -->
    <div class="card shadow-sm mb-4">
      <div class="card-header bg-white fw-semibold">Upcoming / Booked Treks</div>
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr><th>#</th><th>Trek</th><th>Trek Date</th><th>Booked On</th><th>Payment</th><th>Trek Status</th><th>Action</th></tr>
          </thead>
          <tbody>
            <tr v-for="b in current" :key="b.id">
              <td>{{ b.id }}</td>
              <td class="fw-semibold">{{ b.trek_name }}</td>
              <td>{{ b.start_date }}</td>
              <td>{{ b.booking_date }}</td>
              <td>{{ b.payment_status }}</td>
              <td><span class="badge bg-secondary">{{ b.trek_status }}</span></td>
              <td>
                <!-- trek start ho gaya toh cancel button nahi -->
                <button v-if="b.trek_status !== 'ongoing'" class="btn btn-sm btn-outline-danger" @click="cancelBooking(b)">Cancel</button>
              </td>
            </tr>
            <tr v-if="current.length === 0">
              <td colspan="7" class="text-center text-secondary">no upcoming treks</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- history -->
    <div class="card shadow-sm">
      <div class="card-header bg-white fw-semibold">Trekking History</div>
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr><th>#</th><th>Trek</th><th>Trek Date</th><th>Booked On</th><th>Status</th><th>Completed On</th></tr>
          </thead>
          <tbody>
            <tr v-for="b in history" :key="b.id">
              <td>{{ b.id }}</td>
              <td class="fw-semibold">{{ b.trek_name }}</td>
              <td>{{ b.start_date }}</td>
              <td>{{ b.booking_date }}</td>
              <td><span class="badge" :class="badge(b.status)">{{ b.status }}</span></td>
              <td>{{ b.completed_on || '-' }}</td>
            </tr>
            <tr v-if="history.length === 0">
              <td colspan="6" class="text-center text-secondary">no history yet</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
