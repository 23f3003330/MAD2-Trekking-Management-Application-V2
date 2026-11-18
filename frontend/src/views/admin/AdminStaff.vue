<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMsg } from '../../api'

const staff = ref([])
const search = ref('')
const msg = ref('')
const error = ref('')

const showForm = ref(false)
const editId = ref(null)
const emptyForm = { name: '', email: '', password: '', experience: '', specialization: '' }
const form = ref({ ...emptyForm })

async function loadStaff() {
  try {
    const res = await api.get('/admin/staff', { params: { q: search.value } })
    staff.value = res.data.staff
  } catch (err) {
    error.value = errorMsg(err)
  }
}

function openAdd() {
  form.value = { ...emptyForm }
  editId.value = null
  showForm.value = true
}

function openEdit(s) {
  form.value = { ...s, password: '' } // password khali, bharoge tabhi change hoga
  editId.value = s.id
  showForm.value = true
}

async function saveStaff() {
  msg.value = ''
  error.value = ''
  try {
    if (editId.value) {
      await api.put('/admin/staff/' + editId.value, form.value)
      msg.value = 'staff updated'
    } else {
      await api.post('/admin/staff', form.value)
      msg.value = 'staff added, they can login now'
    }
    showForm.value = false
    loadStaff()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function deleteStaff(s) {
  if (!confirm('delete staff ' + s.name + '?')) return
  try {
    await api.delete('/admin/staff/' + s.id)
    msg.value = 'staff deleted'
    loadStaff()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function toggleBlock(s) {
  try {
    const res = await api.put('/admin/users/' + s.id + '/toggle')
    msg.value = res.data.message
    loadStaff()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

onMounted(loadStaff)
</script>

<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h4 class="fw-bold mb-0">Trek Staff</h4>
      <button class="btn btn-success" @click="openAdd"><i class="bi bi-plus-lg"></i> Add Staff</button>
    </div>

    <div v-if="msg" class="alert alert-success py-2">{{ msg }}</div>
    <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>

    <div v-if="showForm" class="card shadow-sm mb-4">
      <div class="card-header bg-white fw-semibold">{{ editId ? 'Edit Staff' : 'Add Staff' }}</div>
      <div class="card-body">
        <div class="row g-3">
          <div class="col-md-6">
            <label class="form-label small">Name *</label>
            <input v-model="form.name" class="form-control" />
          </div>
          <div class="col-md-6">
            <label class="form-label small">Email *</label>
            <!-- email edit nahi hoga, login id hai -->
            <input v-model="form.email" type="email" class="form-control" :disabled="editId" />
          </div>
          <div class="col-md-4">
            <label class="form-label small">{{ editId ? 'New Password (optional)' : 'Password *' }}</label>
            <input v-model="form.password" type="password" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label small">Experience (years)</label>
            <input v-model="form.experience" type="number" min="0" class="form-control" />
          </div>
          <div class="col-md-4">
            <label class="form-label small">Specialization</label>
            <input v-model="form.specialization" class="form-control" placeholder="eg. snow treks" />
          </div>
        </div>
        <div class="mt-3 d-flex gap-2">
          <button class="btn btn-success" @click="saveStaff">Save</button>
          <button class="btn btn-outline-secondary" @click="showForm = false">Cancel</button>
        </div>
      </div>
    </div>

    <div class="input-group mb-3">
      <input v-model="search" class="form-control" placeholder="search by staff name or id" @keyup.enter="loadStaff" />
      <button class="btn btn-outline-secondary" @click="loadStaff"><i class="bi bi-search"></i></button>
    </div>

    <div class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>#</th><th>Name</th><th>Email</th><th>Experience</th>
              <th>Specialization</th><th>Treks</th><th>Status</th><th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in staff" :key="s.id">
              <td>{{ s.id }}</td>
              <td class="fw-semibold">{{ s.name }}</td>
              <td>{{ s.email }}</td>
              <td>{{ s.experience }} yrs</td>
              <td>{{ s.specialization }}</td>
              <td>{{ s.trek_count }}</td>
              <td>
                <span v-if="s.is_active" class="badge bg-success">active</span>
                <span v-else class="badge bg-danger">blacklisted</span>
              </td>
              <td class="text-nowrap">
                <button class="btn btn-sm btn-outline-primary me-1" @click="openEdit(s)"><i class="bi bi-pencil"></i></button>
                <button class="btn btn-sm me-1" :class="s.is_active ? 'btn-outline-warning' : 'btn-outline-success'"
                        @click="toggleBlock(s)">
                  {{ s.is_active ? 'Block' : 'Unblock' }}
                </button>
                <button class="btn btn-sm btn-outline-danger" @click="deleteStaff(s)"><i class="bi bi-trash"></i></button>
              </td>
            </tr>
            <tr v-if="staff.length === 0">
              <td colspan="8" class="text-center text-secondary">no staff found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
