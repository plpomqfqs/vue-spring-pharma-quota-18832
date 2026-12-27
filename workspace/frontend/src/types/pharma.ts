export interface Clinic {
  id: number;
  clinicCode: string;
  name: string;
  region: string;
  licenseTier: string;
  c2Quota30d: number;
  c3Quota30d: number;
  c4Quota30d: number;
  active: boolean;
}

export interface SkuLot {
  id: number;
  lotCode: string;
  skuCode: string;
  drugName: string;
  scheduleClass: 'OTC' | 'CII' | 'CIII' | 'CIV';
  availableQty: number;
  unitPrice: number;
  expiresOn: string;
  recalled?: boolean;
  recallReason?: string | null;
  recalledAt?: string | null;
}

export interface OrderLineResponse {
  id: number;
  lotCode: string;
  skuCode: string;
  drugName: string;
  scheduleClass: string;
  quantity: number;
  unitPrice: number;
  lineTotal: number;
  lineStatus?: string | null;
  parentLineId?: number | null;
}

export interface OrderResponse {
  id: number;
  orderNumber: string;
  clinicId: number;
  clinicCode: string;
  status: string;
  totalAmount: number;
  notes: string | null;
  placedAt: string;
  items: OrderLineResponse[];
}

export interface CreateOrderPayload {
  clinicId: number;
  notes: string;
  items: Array<{ lotCode: string; quantity: number }>;
}
