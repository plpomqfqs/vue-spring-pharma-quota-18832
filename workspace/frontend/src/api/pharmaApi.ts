import type { Clinic, CreateOrderPayload, OrderResponse, SkuLot } from '../types/pharma';

export class ApiError extends Error {
  status: number;
  body: Record<string, unknown>;

  constructor(status: number, body: Record<string, unknown>) {
    const msg = typeof body.message === 'string' ? body.message : `HTTP ${status}`;
    super(msg);
    this.status = status;
    this.body = body;
  }
}

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      Accept: 'application/json',
      ...(init?.headers ?? {}),
    },
    ...init,
  });
  const text = await resp.text();
  const parsed = text ? (JSON.parse(text) as Record<string, unknown>) : {};
  if (!resp.ok) {
    throw new ApiError(resp.status, parsed);
  }
  return parsed as unknown as T;
}

export function fetchClinics(): Promise<Clinic[]> {
  return requestJson<Clinic[]>('/api/clinics');
}

export function fetchLots(): Promise<SkuLot[]> {
  return requestJson<SkuLot[]>('/api/lots');
}

export function fetchOrders(limit = 40): Promise<OrderResponse[]> {
  return requestJson<OrderResponse[]>(`/api/orders?limit=${limit}`);
}

export function createOrder(payload: CreateOrderPayload): Promise<OrderResponse> {
  return requestJson<OrderResponse>('/api/orders/', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}
