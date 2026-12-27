<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { ApiError, createOrder, fetchClinics, fetchLots, fetchOrders } from './api/pharmaApi';
import OrderTable from './components/OrderTable.vue';
import type { Clinic, OrderResponse, SkuLot } from './types/pharma';

const clinics = ref<Clinic[]>([]);
const lots = ref<SkuLot[]>([]);
const orders = ref<OrderResponse[]>([]);

const selectedClinicId = ref<number>(1);
const selectedLotCode = ref<string>('');
const quantity = ref<number>(5);
const notes = ref<string>('Standard wholesale order');
const submitting = ref<boolean>(false);
const errorMsg = ref<string>('');
const successMsg = ref<string>('');

const selectedLot = computed(() => lots.value.find((l) => l.lotCode === selectedLotCode.value) ?? null);

async function loadData() {
  const [clinicRows, lotRows, orderRows] = await Promise.all([
    fetchClinics(),
    fetchLots(),
    fetchOrders(40),
  ]);
  clinics.value = clinicRows;
  lots.value = lotRows;
  orders.value = orderRows;
  if (!selectedLotCode.value && lotRows.length > 0) {
    selectedLotCode.value = lotRows[0].lotCode;
  }
}

async function submitOrder() {
  errorMsg.value = '';
  successMsg.value = '';
  submitting.value = true;
  try {
    const created = await createOrder({
      clinicId: selectedClinicId.value,
      notes: notes.value,
      items: [{ lotCode: selectedLotCode.value, quantity: Number(quantity.value) }],
    });
    successMsg.value = `Order ${created.orderNumber} created (${created.status}) totaling $${Number(created.totalAmount).toFixed(2)}.`;
    await loadData();
  } catch (err) {
    if (err instanceof ApiError) {
      errorMsg.value = err.message;
    } else {
      errorMsg.value = 'Unexpected checkout error';
    }
  } finally {
    submitting.value = false;
  }
}

onMounted(loadData);
</script>

<template>
  <div>
    <div class="grid-2">
      <section class="card" data-testid="checkout-card">
        <h2>Place Wholesale Order (V1 OTC Baseline)</h2>

        <div v-if="errorMsg" class="banner banner-danger" data-testid="checkout-error">
          {{ errorMsg }}
        </div>
        <div v-if="successMsg" class="banner banner-ok" data-testid="checkout-success">
          {{ successMsg }}
        </div>

        <form @submit.prevent="submitOrder">
          <div class="field">
            <label for="clinic-select">Clinic</label>
            <select id="clinic-select" v-model.number="selectedClinicId" data-testid="clinic-select">
              <option v-for="c in clinics" :key="c.id" :value="c.id">
                {{ c.clinicCode }} - {{ c.name }} ({{ c.licenseTier }})
              </option>
            </select>
          </div>

          <div class="field">
            <label for="lot-select">SKU Lot</label>
            <select id="lot-select" v-model="selectedLotCode" data-testid="lot-select">
              <option v-for="l in lots" :key="l.lotCode" :value="l.lotCode">
                {{ l.lotCode }} | {{ l.drugName }} [{{ l.scheduleClass }}] (Avail: {{ l.availableQty }}, ${{ Number(l.unitPrice).toFixed(2) }})
              </option>
            </select>
          </div>

          <div class="field">
            <label for="quantity-input">Quantity</label>
            <input
              id="quantity-input"
              v-model.number="quantity"
              type="number"
              min="1"
              data-testid="quantity-input"
            />
          </div>

          <div class="field">
            <label for="notes-input">Order Notes</label>
            <input id="notes-input" v-model="notes" type="text" data-testid="notes-input" />
          </div>

          <p v-if="selectedLot" style="font-size: 0.86rem; color: var(--muted)">
            Estimated total: ${{ (Number(selectedLot.unitPrice) * Number(quantity || 0)).toFixed(2) }}
          </p>

          <button type="submit" class="btn btn-primary" :disabled="submitting" data-testid="submit-order-btn">
            {{ submitting ? 'Submitting...' : 'Submit Order' }}
          </button>
        </form>
      </section>
    </div>

    <OrderTable :orders="orders" />
  </div>
</template>
