export type Urls = { orders: string; menu: string; payments: string; customers: string };
export type Call = (url: string) => Promise<any>;
export type Screen = (call: Call, u: Urls, id: string) => Promise<unknown>;

// The phone app's "my order" screen: dish names and photos. No descriptions, no customer details.
export const appMyOrder: Screen = async (call, u, id) => {
  const order = await call(`${u.orders}/orders/${id}`);
  const [dishes, payment] = await Promise.all([
    call(`${u.menu}/dishes?ids=${order.dishes.join(",")}`),
    call(`${u.payments}/payments/${id}`),
  ]);
  return {
    order: order.id, status: payment.status, total: order.total,
    dishes: dishes.map((d: any) => ({ name: d.name, photo: d.photo })),
  };
};
