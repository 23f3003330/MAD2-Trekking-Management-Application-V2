<script setup>
import { auth } from '../../api'
</script>

<template>
  <div class="container py-4">
    <h4 class="fw-bold">Admin Dashboard</h4>
    <p class="text-secondary">welcome {{ auth.user.name }}, more stuff coming soon</p>
  </div>
</template>
