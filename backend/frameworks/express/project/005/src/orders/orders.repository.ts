import type { Order } from "./orders.types.ts";

const orders: Order[] = [];
let nextId = 1;

export const ordersRepository = {
  async create(input: Omit<Order, "id">): Promise<Order> {
    const order: Order = { id: String(nextId++), ...input };
    orders.push(order);
    return order;
  },

  async findById(id: string): Promise<Order | null> {
    return orders.find((o) => o.id === id) ?? null;
  },

  async updateStatus(id: string, status: Order["status"]): Promise<Order | null> {
    const order = orders.find((o) => o.id === id);
    if (!order) return null;
    order.status = status;
    return order;
  },
};
