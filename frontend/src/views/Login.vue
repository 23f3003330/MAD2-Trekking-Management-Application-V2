<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { saveLogin, errorMsg } from '../api'
import { homeFor } from '../router'

const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')

async function doLogin() {
  error.value = ''
  if (!email.value || !password.value) {
    error.value = 'please fill email and password'
    return
  }
  try {
    const res = await api.post('/login', { email: email.value, password: password.value })
    saveLogin(res.data.token, res.data.user)
    // role ke hisaab se dashboard pe bhejo
    router.push(homeFor(res.data.user.role))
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
          <h4 class="fw-bold mt-2">TrekMate</h4>
          <p class="text-secondary small">login to continue</p>
        </div>

        <div class="card shadow-sm">
          <div class="card-body p-4">
            <div v-if="error" class="alert alert-danger py-2 small">{{ error }}</div>

            <div class="mb-3">
              <label class="form-label small fw-semibold">Email</label>
              <input v-model="email" type="email" class="form-control" placeholder="you@example.com" />
            </div>
            <div class="mb-4">
              <label class="form-label small fw-semibold">Password</label>
              <input v-model="password" type="password" class="form-control" @keyup.enter="doLogin" />
            </div>

            <button class="btn btn-success w-100" @click="doLogin">Login</button>

            <p class="text-center mt-3 mb-0 small">
              new trekker?
              <router-link to="/register" class="text-decoration-none fw-semibold">register here</router-link>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
