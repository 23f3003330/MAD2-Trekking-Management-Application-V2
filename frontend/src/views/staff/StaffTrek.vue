<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api, { errorMsg } from '../../api'

const route = useRoute()
const trekId = route.params.id // url se trek id

const trek = ref(null)
const participants = ref([])
const slots = ref(0)
const msg = ref('')
const error = ref('')

async function loadTrek() {
  try {
    const res = await api.get('/staff/treks/' + trekId)
    trek.value = res.data.trek
    participants.value = res.data.participants
    slots.value = res.data.trek.available_slots
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function saveSlots() {
  msg.value = ''
  error.value = ''
  try {
    const res = await api.put('/staff/treks/' + trekId + '/slots', { available_slots: slots.value })
    msg.value = res.data.message
    loadTrek()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function changeStatus(status) {
  msg.value = ''
  error.value = ''
  try {
    const res = await api.put('/staff/treks/' + trekId + '/status', { status: status })
    msg.value = res.data.message
    loadTrek()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function removeUser(b) {
  if (!confirm('remove ' + b.user_name + ' from this trek?')) return
  try {
    const res = await api.put('/staff/bookings/' + b.id + '/remove')
    msg.value = res.data.message
    loadTrek()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

function badge(status) {
  if (status === 'booked') return 'bg-primary'
  if (status === 'completed') return 'bg-success'
  return 'bg-danger'
}

onMounted(loadTrek)
</script>

<template>
  <div class="container py-4">
    <router-link to="/staff" class="text-decoration-none small"><i class="bi bi-arrow-left"></i> back</router-link>

    <div v-if="msg" class="alert alert-success py-2 mt-3">{{ msg }}</div>
    <div v-if="error" class="alert alert-danger py-2 mt-3">{{ error }}</div>

    <div v-if="trek" class="mt-3">
      <div class="d-flex justify-content-between align-items-center">
        <h4 class="fw-bold mb-0">{{ trek.name }}</h4>
        <span class="badge bg-secondary fs-6">{{ trek.status }}</span>
      </div>
      <p class="text-secondary">{{ trek.location }} | start {{ trek.start_date }} | {{ trek.duration }} days | {{ trek.difficulty }}</p>

      <div class="row g-3 mb-4">
        <!-- slots update -->
        <div class="col-md-5">
          <div class="card shadow-sm h-100">
            <div class="card-header bg-white fw-semibold">Available Slots</div>
            <div class="card-body">
              <p class="small text-secondary mb-2">total {{ trek.total_slots }}, booked {{ trek.trekker_count }}</p>
              <div class="input-group">
                <input v-model="slots" type="number" min="0" class="form-control" />
                <button class="btn btn-success" @click="saveSlots">Update</button>
              </div>
            </div>
          </div>
        </div>

        <!-- status buttons -->
        <div class="col-md-7">
          <div class="card shadow-sm h-100">
            <div class="card-header bg-white fw-semibold">Trek Status</div>
            <div class="card-body d-flex flex-wrap gap-2">
              <button class="btn btn-outline-success" @click="changeStatus('open')">Open</button>
              <button class="btn btn-outline-secondary" @click="changeStatus('closed')">Closed</button>
              <button class="btn btn-outline-primary" @click="changeStatus('ongoing')">Started / Ongoing</button>
              <button class="btn btn-outline-dark" @click="changeStatus('completed')">Completed</button>
            </div>
          </div>
        </div>
      </div>

      <!-- participants -->
      <div class="card shadow-sm">
        <div class="card-header bg-white fw-semibold">Participants ({{ participants.length }})</div>
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr><th>#</th><th>Name</th><th>Email</th><th>Booked On</th><th>Status</th><th>Payment</th><th>Action</th></tr>
            </thead>
            <tbody>
              <tr v-for="b in participants" :key="b.id">
                <td>{{ b.id }}</td>
                <td>{{ b.user_name }}</td>
                <td>{{ b.user_email }}</td>
                <td>{{ b.booking_date }}</td>
                <td><span class="badge" :class="badge(b.status)">{{ b.status }}</span></td>
                <td>{{ b.payment_status }}</td>
                <td>
                  <button v-if="b.status === 'booked'" class="btn btn-sm btn-outline-danger" @click="removeUser(b)">Remove</button>
                </td>
              </tr>
              <tr v-if="participants.length === 0">
                <td colspan="7" class="text-center text-secondary">no one booked yet</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>
