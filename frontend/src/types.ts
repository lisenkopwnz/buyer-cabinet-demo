export type DemoState = "received" | "matching" | "offer_ready";

export interface Offer {
  productName: string;
  supplierSku: string;
  unitPriceRubles: string;
  lineTotalRubles: string;
  shippingEta: string | null;
  isDemoCompletion: boolean;
}

export interface OrderItem {
  id: number;
  position: number;
  requestedName: string;
  quantity: string;
  unit: string;
  status: "matched" | "pending";
  offer: Offer | null;
}

export interface OrderData {
  number: string;
  demoState: DemoState;
  customer: {
    name: string;
    inn: string;
    kpp: string;
    address: string;
    email: string;
    isFictional: boolean;
  };
  processing: {
    status: "received" | "matching" | "offer_ready";
    label: string;
    message: string;
    nextStep: string;
    customerActionRequired: boolean;
  };
  payment: {
    status: "unpaid" | "paid";
    label: string;
  };
  items: OrderItem[];
  summary: {
    pricedCount: number;
    totalCount: number;
    amountRubles: string | null;
    isFinal: boolean;
    notice: string;
  };
  invoice: {
    available: boolean;
    number: string | null;
    amountRubles: string | null;
    downloadUrl: string | null;
    isTraining: boolean;
    notice: string | null;
  };
}
