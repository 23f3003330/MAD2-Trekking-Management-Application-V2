<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMsg } from '../../api'

const treks = ref([])
const staffList = ref([])
const search = ref('')
const msg = ref('')
const error = ref('')

// form ke liye
const showForm = ref(false)
const editId = ref(null) // null = naya trek, warna edit
const emptyForm = {
  name: '', location: '', difficulty: 'easy', duration: '',
  start_date: '', total_slots: '', price: '', description: '', status: 'pending',
}
const form = ref({ ...emptyForm })

// har trek ke liye dropdown me kaunsa staff select hua
const selectedStaff = ref({})

async function loadTreks() {
  try {
    const res = await api.get('/admin/treks', { params: { q: search.value } })
    treks.value = res.data.treks
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function loadStaff() {
  const res = await api.get('/admin/staff')
  staffList.value = res.data.staff
}

function openAdd() {
  form.value = { ...emptyForm }
  editId.value = null
  showForm.value = true
}

function openEdit(trek) {
  form.value = { ...trek } // copy bana liya taaki table wala data direct change na ho
  editId.value = trek.id
  showForm.value = true
}

async function saveTrek() {
  msg.value = ''
  error.value = ''
  try {
    if (editId.value) {
      await api.put('/admin/treks/' + editId.value, form.value)
      msg.value = 'trek updated'
    } else {
      await api.post('/admin/treks', form.value)
      msg.value = 'trek added'
    }
    showForm.value = false
    loadTreks()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function deleteTrek(trek) {
  if (!confirm('delete ' + trek.name + '? all its bookings will also be deleted')) return
  try {
    await api.delete('/admin/treks/' + trek.id)
    msg.value = 'trek deleted'
    loadTreks()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function assignStaff(trek) {
  msg.value = ''
  error.value = ''
  try {
    const res = await api.put('/admin/treks/' + trek.id + '/assign', {
      staff_id: selectedStaff.value[trek.id],
    })
    msg.value = res.data.message
    loadTreks()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

onMounted(() => {
  loadTreks()
  loadStaff()
})
</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="fw-bold mb-0">Treks</h4>
      <button class="btn btn-success" @click="openAdd"><i class="bi bi-plus-lg"></i> Add Trek</button>
    </div>

    <div v-if="msg" class="alert alert-success py-2">{{ msg }}</div>
    <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>

    <!-- add / edit form -->
    <div v-if="showForm" class="card shadow-sm mb-4">
      <div class="card-header bg-white fw-semibold">{{ editId ? 'Edit Trek' : 'Add Trek' }}</div>
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-6">
            <label class="form-label small">Trek Name *</label>
            <input v-model="form.name" class="form-control" />
          </div>
          <div class="col-md-6">
            <label class="form-label small">Location *</label>
            <input v-model="form.location" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label small">Difficulty *</label>
            <select v-model="form.difficulty" class="form-select">
              <option value="easy">easy</option>
              <option value="moderate">moderate</option>
              <option value="hard">hard</option>
            </select>
          </div>
          <div class="col-md-4">
            <label class="form-label small">Duration (days) *</label>
            <input v-model="form.duration" type="number" min="1" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label small">Start Date *</label>
            <input v-model="form.start_date" type="date" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label small">Total Slots *</label>
            <input v-model="form.total_slots" type="number" min="1" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label small">Price (Rs)</label>
            <input v-model="form.price" type="number" min="0" class="form-control" />
          </div>
          <!-- status sirf edit me dikhega, naya trek hamesha pending -->
          <div class="col-md-4" v-if="editId">
            <label class="form-label small">Status</label>
            <select v-model="form.status" class="form-select">
              <option>pending</option><option>approved</option><option>open</option>
              <option>closed</option><option>ongoing</option><option>completed</option>
            </select>
          </div>
          <div class="col-12">
            <label class="form-label small">Description</label>
            <textarea v-model="form.description" rows="2" class="form-control"></textarea>
          </div>
        </div>
        <div class="mt-3 d-flex gap-2">
          <button class="btn btn-success" @click="saveTrek">Save</button>
          <button class="btn btn-outline-secondary" @click="showForm = false">Cancel</button>
        </div>
      </div>
    </div>

    <!-- search -->
    <div class="input-group mb-3">
      <input v-model="search" class="form-control" placeholder="search by trek name or id" @keyup.enter="loadTreks" />
      <button class="btn btn-outline-secondary" @click="loadTreks"><i class="bi bi-search"></i></button>
    </div>

    <div class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>#</th><th>Name</th><th>Location</th><th>Difficulty</th><th>Days</th>
              <th>Start</th><th>Slots</th><th>Status</th><th>Staff</th><th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="t in treks" :key="t.id">
              <td>{{ t.id }}</td>
              <td class="fw-semibold">{{ t.name }}</td>
              <td>{{ t.location }}</td>
              <td>{{ t.difficulty }}</td>
              <td>{{ t.duration }}</td>
              <td>{{ t.start_date }}</td>
              <td>{{ t.available_slots }}/{{ t.total_slots }}</td>
              <td><span class="badge bg-secondary">{{ t.status }}</span></td>
              <td style="min-width: 200px">
                <div class="input-group input-group-sm">
                  <select v-model="selectedStaff[t.id]" class="form-select">
                    <option :value="undefined">{{ t.staff_name || 'select staff' }}</option>
                    <option v-for="s in staffList" :key="s.id" :value="s.id">{{ s.name }}</option>
                  </select>
                  <button class="btn btn-outline-success" @click="assignStaff(t)">Assign</button>
                </div>
              </td>
              <td class="text-nowrap">
                <button class="btn btn-sm btn-outline-primary me-1" @click="openEdit(t)"><i class="bi bi-pencil"></i></button>
                <button class="btn btn-sm btn-outline-danger" @click="deleteTrek(t)"><i class="bi bi-trash"></i></button>
              </td>
            </tr>
            <tr v-if="treks.length === 0">
              <td colspan="10" class="text-center text-secondary">no treks found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
