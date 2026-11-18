<script setup>
import { ref, onMounted } from 'vue'
import api, { auth, saveLogin, errorMsg } from '../../api'

const name = ref('')
const email = ref('')
const password = ref('')
const msg = ref('')
const error = ref('')

onMounted(async () => {
  const res = await api.get('/user/profile')
  name.value = res.data.user.name
  email.value = res.data.user.email
})

async function saveProfile() {
  msg.value = ''
  error.value = ''
  try {
    const res = await api.put('/user/profile', { name: name.value, password: password.value })
    msg.value = res.data.message
    password.value = ''
    // navbar me naya naam dikhe isliye local storage bhi update
    saveLogin(auth.token, res.data.user)
  } catch (err) {
    error.value = errorMsg(err)
  }
}
</script>

<template>
  <div class="container py-4">
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-5">
        <h4 class="fw-bold mb-3">My Profile</h4>
        <div v-if="msg" class="alert alert-success py-2">{{ msg }}</div>
        <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>

        <div class="card shadow-sm">
          <div class="card-body p-4">
            <div class="mb-3">
              <label class="form-label small fw-semibold">Email</label>
              <input :value="email" class="form-control" disabled />
            </div>
            <div class="mb-3">
              <label class="form-label small fw-semibold">Name</label>
              <input v-model="name" class="form-control" />
            </div>
            <div class="mb-4">
              <label class="form-label small fw-semibold">New Password (leave empty to keep old)</label>
              <input v-model="password" type="password" class="form-control" />
            </div>
            <button class="btn btn-success w-100" @click="saveProfile">Save</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
