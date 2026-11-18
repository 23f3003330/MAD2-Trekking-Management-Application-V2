<script setup>
import { ref, computed, onMounted } from 'vue'
import api, { auth, errorMsg } from '../../api'

const treks = ref([])
const error = ref('')

onMounted(async () => {
  try {
    const res = await api.get('/staff/treks')
    treks.value = res.data.treks
  } catch (err) {
    error.value = errorMsg(err)
  }
})

// sab treks ke trekkers ka total
const totalTrekkers = computed(() => {
  let total = 0
  for (const t of treks.value) total += t.trekker_count
  return total
})
</script>

<template>
  <div class="container py-4">
    <h4 class="fw-bold">Staff Dashboard</h4>
    <p class="text-secondary">welcome {{ auth.user.name }}</p>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="row g-3 mb-4">
      <div class="col-6 col-md-3">
        <div class="card shadow-sm text-center p-3">
          <i class="bi bi-signpost-2 fs-3 text-success"></i>
          <h3 class="fw-bold mb-0">{{ treks.length }}</h3>
          <small class="text-secondary">Assigned Treks</small>
        </div>
      </div>
      <div class="col-6 col-md-3">
        <div class="card shadow-sm text-center p-3">
          <i class="bi bi-people fs-3 text-primary"></i>
          <h3 class="fw-bold mb-0">{{ totalTrekkers }}</h3>
          <small class="text-secondary">Registered Trekkers</small>
        </div>
      </div>
    </div>

    <div class="row g-3">
      <div class="col-md-6 col-lg-4" v-for="t in treks" :key="t.id">
        <div class="card shadow-sm h-100">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <h5 class="fw-bold">{{ t.name }}</h5>
              <span class="badge bg-secondary align-self-start">{{ t.status }}</span>
            </div>
            <p class="text-secondary small mb-2"><i class="bi bi-geo-alt"></i> {{ t.location }}</p>
            <p class="small mb-1">start: {{ t.start_date }} | {{ t.duration }} days | {{ t.difficulty }}</p>
            <p class="small mb-3">trekkers: <b>{{ t.trekker_count }}</b> | slots left: <b>{{ t.available_slots }}</b>/{{ t.total_slots }}</p>
            <router-link :to="'/staff/trek/' + t.id" class="btn btn-sm btn-success">Manage</router-link>
          </div>
        </div>
      </div>
      <div v-if="treks.length === 0" class="text-secondary">no treks assigned to you yet</div>
    </div>
  </div>
</template>
