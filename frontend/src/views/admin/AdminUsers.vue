<script setup>
import { ref, onMounted } from 'vue'
import api, { errorMsg } from '../../api'

const users = ref([])
const search = ref('')
const msg = ref('')
const error = ref('')

async function loadUsers() {
  try {
    const res = await api.get('/admin/users', { params: { q: search.value } })
    users.value = res.data.users
  } catch (err) {
    error.value = errorMsg(err)
  }
}

async function toggleBlock(u) {
  try {
    const res = await api.put('/admin/users/' + u.id + '/toggle')
    msg.value = res.data.message
    loadUsers()
  } catch (err) {
    error.value = errorMsg(err)
  }
}

onMounted(loadUsers)
</script>

<template>
  <div class="container py-4">
    <h4 class="fw-bold mb-3">Trekkers</h4>

    <div v-if="msg" class="alert alert-success py-2">{{ msg }}</div>
    <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>

    <div class="input-group mb-3">
      <input v-model="search" class="form-control" placeholder="search by user name or id" @keyup.enter="loadUsers" />
      <button class="btn btn-outline-secondary" @click="loadUsers"><i class="bi bi-search"></i></button>
    </div>

    <div class="card shadow-sm">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr><th>#</th><th>Name</th><th>Email</th><th>Joined</th><th>Bookings</th><th>Status</th><th>Action</th></tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id">
              <td>{{ u.id }}</td>
              <td class="fw-semibold">{{ u.name }}</td>
              <td>{{ u.email }}</td>
              <td>{{ u.created_at }}</td>
              <td>{{ u.booking_count }}</td>
              <td>
                <span v-if="u.is_active" class="badge bg-success">active</span>
                <span v-else class="badge bg-danger">blacklisted</span>
              </td>
              <td>
                <button class="btn btn-sm" :class="u.is_active ? 'btn-outline-warning' : 'btn-outline-success'"
                        @click="toggleBlock(u)">
                  {{ u.is_active ? 'Block' : 'Unblock' }}
                </button>
              </td>
            </tr>
            <tr v-if="users.length === 0">
              <td colspan="7" class="text-center text-secondary">no users found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
