<script setup>
import { useRouter, useRoute } from 'vue-router'
import { auth, logout } from '../api'

const router = useRouter()
const route = useRoute()

// har role ke alag links
function links() {
  const role = auth.user.role
  if (role === 'admin') {
    return [
      { text: 'Dashboard', to: '/admin', icon: 'grid' },
      { text: 'Treks', to: '/admin/treks', icon: 'signpost-2' },
      { text: 'Staff', to: '/admin/staff', icon: 'person-badge' },
      { text: 'Users', to: '/admin/users', icon: 'people' },
      { text: 'Bookings', to: '/admin/bookings', icon: 'journal-text' },
    ]
  }
  if (role === 'staff') {
    return [
      { text: 'Dashboard', to: '/staff', icon: 'grid' },
    ]
  }
  return [
    { text: 'Treks', to: '/user', icon: 'grid' },
    { text: 'My Bookings', to: '/user/bookings', icon: 'journal-text' },
    { text: 'Profile', to: '/user/profile', icon: 'person-circle' },
  ]
}

function doLogout() {
  logout()
  router.push('/login')
}
</script>

<template>
  <nav class="navbar navbar-dark bg-dark sticky-top">
    <div class="container-fluid gap-3">
      <span class="navbar-brand fw-bold">
        <i class="bi bi-triangle-fill text-success me-1"></i> TrekMate
      </span>

      <template v-if="auth.user">
        <ul class="navbar-nav flex-row gap-1 me-auto">
          <li class="nav-item" v-for="l in links()" :key="l.to">
            <router-link
              :to="l.to"
              class="nav-link px-3 rounded"
              :class="route.path === l.to ? 'bg-success text-white' : 'text-light'"
            >
              <i :class="'bi bi-' + l.icon + ' me-1'"></i>{{ l.text }}
            </router-link>
          </li>
        </ul>

        <div class="d-flex align-items-center gap-2">
          <span class="text-light small">{{ auth.user.name }} ({{ auth.user.role }})</span>
          <button class="btn btn-sm btn-outline-light" @click="doLogout">
            <i class="bi bi-box-arrow-right"></i> Logout
          </button>
        </div>
      </template>
    </div>
  </nav>
</template>
