<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { errorMsg } from '../api'

const router = useRouter()
const form = ref({ name: '', email: '', phone: '', password: '' })
const error = ref('')
const success = ref('')

async function doRegister() {
  error.value = ''
  success.value = ''

  // simple frontend checks, backend bhi check karta hai
  if (!form.value.name || !form.value.email || !form.value.password) {
    error.value = 'name, email and password are required'
    return
  }
  if (form.value.password.length < 4) {
    error.value = 'password should be atleast 4 characters'
    return
  }

  try {
    const res = await api.post('/register', form.value)
    success.value = res.data.message
    // 1.5 sec baad login page pe bhej do
    setTimeout(() => router.push('/login'), 1500)
  } catch (err) {
    error.value = errorMsg(err)
  }
}
</script>

<template>
  <div class="container py-5">
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-4">
        <div class="text-center mb-4">
          <i class="bi bi-triangle-fill text-success fs-1"></i>
          <h4 class="fw-bold mt-2">Create account</h4>
          <p class="text-secondary small">register as a trekker</p>
        </div>

        <div class="card shadow-sm">
          <div class="card-body p-4">
            <div v-if="error" class="alert alert-danger py-2 small">{{ error }}</div>
            <div v-if="success" class="alert alert-success py-2 small">{{ success }}</div>

            <div class="mb-3">
              <label class="form-label small fw-semibold">Name</label>
              <input v-model="form.name" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label small fw-semibold">Email</label>
              <input v-model="form.email" type="email" class="form-control" />
            </div>
            <div class="mb-3">
              <label class="form-label small fw-semibold">Phone</label>
              <input v-model="form.phone" class="form-control" />
            </div>
            <div class="mb-4">
              <label class="form-label small fw-semibold">Password</label>
              <input v-model="form.password" type="password" class="form-control" />
            </div>

            <button class="btn btn-success w-100" @click="doRegister">Register</button>

            <p class="text-center mt-3 mb-0 small">
              already have account?
              <router-link to="/login" class="text-decoration-none fw-semibold">login</router-link>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
