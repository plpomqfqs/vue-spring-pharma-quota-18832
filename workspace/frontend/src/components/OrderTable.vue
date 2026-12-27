<script setup lang="ts">
import type { OrderResponse } from '../types/pharma';

defineProps<{
  orders: OrderResponse[];
}>();

function statusBadgeClass(status: string): string {
  if (status === 'RECALL_HOLD') return 'badge badge-danger';
  if (status === 'PARTIAL_BACKORDER' || status === 'BACKORDERED') return 'badge badge-warn';
  if (status === 'CONFIRMED' || status === 'READY_TO_SHIP') return 'badge badge-ok';
  return 'badge badge-muted';
}

function fmtMoney(val: number): string {
  return `$${Number(val).toFixed(2)}`;
}
</script>

<template>
  <section class="card" data-testid="orders-section">
    <h2>Recent Wholesale Orders ({{ orders.length }})</h2>
    <div class="table-wrap">
      <table data-testid="orders-table">
        <thead>
          <tr>
            <th>Order #</th>
            <th>Clinic</th>
            <th>Status</th>
            <th>Lines</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="order in orders" :key="order.id" :data-order-number="order.orderNumber">
            <td><strong>{{ order.orderNumber }}</strong></td>
            <td>{{ order.clinicCode }}</td>
            <td>
              <span :class="statusBadgeClass(order.status)" data-testid="order-status-badge">
                {{ order.status }}
              </span>
            </td>
            <td>
              <div v-for="line in order.items" :key="line.id">
                {{ line.lotCode }} ({{ line.scheduleClass }}) x {{ line.quantity }}
                <span v-if="line.lineStatus" class="badge badge-muted">
                  {{ line.lineStatus }}
                </span>
              </div>
            </td>
            <td>{{ fmtMoney(order.totalAmount) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
