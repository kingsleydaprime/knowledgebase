export type OrderStatus = "pending" | "ready" | "collected";

export type Order = {
  id: string;
  dishId: string;
  quantity: number;
  totalNaira: number;
  status: OrderStatus;
};
