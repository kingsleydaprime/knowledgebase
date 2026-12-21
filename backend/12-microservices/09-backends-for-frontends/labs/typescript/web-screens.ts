import type { Screen } from "./app-screens.ts";

// The website's "my order" page: who it's for, each dish's description and price, and the discount.
export const webMyOrder: Screen = async (call, u, id) => {
  const order = await call(`${u.orders}/orders/${id}`);
  const [dishes, payment, customer] = await Promise.all([
    call(`${u.menu}/dishes?ids=${order.dishes.join(",")}`),
    call(`${u.payments}/payments/${id}`),
    call(`${u.customers}/customers/${order.customer}`),
  ]);
  return {
    order: order.id, customer: customer.name, status: payment.status, total: order.total, discount: order.discount,
    dishes: dishes.map((d: any) => ({ name: d.name, description: d.description, price: d.price })),
  };
};
