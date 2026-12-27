<script setup lang="ts">
import CheckoutView from './CheckoutView.vue';
</script>

<template>
  <div class="shell">
    <header class="topbar">
      <div class="brand">
        <span class="brand-dot" aria-hidden="true"></span>
        <div>
          <h1>Pharma Wholesale Allocation Portal</h1>
          <p class="subtitle">Regional Clinic Ordering and Compliance Console</p>
        </div>
      </div>
    </header>
    <main class="main-wrap">
      <CheckoutView />
    </main>
  </div>
</template>
