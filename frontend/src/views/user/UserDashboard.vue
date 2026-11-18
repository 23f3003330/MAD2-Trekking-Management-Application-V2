<script setup>
import { ref, onMounted } from 'vue'
import api, { auth, errorMsg } from '../../api'

const treks = ref([])
const msg = ref('')
const error = ref('')

// filters
const q = ref('')
const difficulty = ref('')
const location = ref('')
const maxDays = ref('')

async function loadTreks() {
  try {
    const res = await api.get('/user/treks', {
      params: { q: q.value, difficulty: difficulty.value, location: location.value, max_days: maxDays.value },
    })
    treks.value = res.data.treks
  } catch (err) {
    error.value = errorMsg(err)
  }
}

function clearFilters() {
  q.value = ''
  difficulty.value = ''
  location.value = ''
  maxDays.value = ''
  loadTreks()
}

async function bookTrek(t) {
  msg.value = ''
  error.value = ''
  if (!confirm('book ' + t.name + ' for Rs ' + t.price + '?')) return
  try {
    const res = await api.post('/user/treks/' + t.id + '/book')
    msg.value = res.data.message
    loadTreks() // slots update dikhane ke liye
  } catch (err) {
    error.value = errorMsg(err)
  }
}

function diffColor(d) {
  if (d === 'easy') return 'bg-success'
  if (d === 'moderate') return 'bg-warning text-dark'
  return 'bg-danger'
}

onMounted(loadTreks)
</script>

<template>
  <div class="container py-4">
    <h4 class="fw-bold">Hi {{ auth.user.name }}, find your next trek</h4>

    <div v-if="msg" class="alert alert-success py-2">{{ msg }}</div>
    <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>

    <!-- search + filters -->
    <div class="card shadow-sm mb-4">
      <div class="card-body">
        <div class="row g-2">
          <div class="col-md-3">
            <input v-model="q" class="form-control" placeholder="trek name" @keyup.enter="loadTreks" />
          </div>
          <div class="col-md-3">
            <input v-model="location" class="form-control" placeholder="location" @keyup.enter="loadTreks" />
          </div>
          <div class="col-md-2">
            <select v-model="difficulty" class="form-select">
              <option value="">any difficulty</option>
              <option value="easy">easy</option>
              <option value="moderate">moderate</option>
              <option value="hard">hard</option>
            </select>
          </div>
          <div class="col-md-2">
            <select v-model="maxDays" class="form-select">
              <option value="">any duration</option>
              <option value="3">upto 3 days</option>
              <option value="5">upto 5 days</option>
              <option value="7">upto 7 days</option>
              <option value="10">upto 10 days</option>
            </select>
          </div>
          <div class="col-md-2 d-flex gap-2">
            <button class="btn btn-success w-100" @click="loadTreks"><i class="bi bi-search"></i></button>
            <button class="btn btn-outline-secondary w-100" @click="clearFilters">clear</button>
          </div>
        </div>
      </div>
    </div>

    <!-- trek cards -->
    <div class="row g-3">
      <div class="col-md-6 col-lg-4" v-for="t in treks" :key="t.id">
        <div class="card shadow-sm h-100">
          <div class="card-body d-flex flex-column">
            <div class="d-flex justify-content-between">
              <h5 class="fw-bold">{{ t.name }}</h5>
              <span class="badge align-self-start" :class="diffColor(t.difficulty)">{{ t.difficulty }}</span>
            </div>
            <p class="text-secondary small mb-2"><i class="bi bi-geo-alt"></i> {{ t.location }}</p>
            <p class="small mb-2">{{ t.description }}</p>
            <p class="small mb-1"><i class="bi bi-calendar"></i> {{ t.start_date }} | {{ t.duration }} days</p>
            <p class="small mb-3"><i class="bi bi-people"></i> {{ t.available_slots }} slots left | Rs {{ t.price }}</p>

            <div class="mt-auto">
              <button v-if="t.already_booked" class="btn btn-secondary w-100" disabled>Already Booked</button>
              <button v-else-if="t.available_slots <= 0" class="btn btn-outline-danger w-100" disabled>Full</button>
              <button v-else class="btn btn-success w-100" @click="bookTrek(t)">Book Now</button>
            </div>
          </div>
        </div>
      </div>
      <div v-if="treks.length === 0" class="text-secondary">no open treks found</div>
    </div>
  </div>
</template>
