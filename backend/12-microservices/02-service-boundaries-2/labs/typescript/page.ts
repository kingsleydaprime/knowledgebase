// The "my order" page: the order, its dishes' names, its payment status and the customer's name, which now live
// in four services. Three ways to build it.
type Urls = { orders: string; menu: string; payments: string; customers: string };

async function get(url: string) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url} answered ${r.status}`);
  return r.json();
}

// Chatty: one call per thing, each waiting for the last. 1 + 4 + 1 + 1 = 7 calls in a row.
export async function pageChatty(u: Urls, id: number) {
  const order = await get(`${u.orders}/orders/${id}`);
  const dishes = [];
  for (const d of order.dishes) dishes.push(await get(`${u.menu}/dishes/${d}`));
  const payment = await get(`${u.payments}/payments/${id}`);
  const customer = await get(`${u.customers}/customers/${order.customer}`);
  return { order: id, customer: customer.name, dishes: dishes.map((d) => d.name), payment: payment.status };
}

// Coarse and parallel: the dishes in one call, and everything that only needs the order fetched at the same
// time. 4 calls, but only 2 one after the other.
export async function pageParallel(u: Urls, id: number) {
  const order = await get(`${u.orders}/orders/${id}`);
  const [dishes, payment, customer] = await Promise.all([
    get(`${u.menu}/dishes?ids=${order.dishes.join(",")}`),
    get(`${u.payments}/payments/${id}`),
    get(`${u.customers}/customers/${order.customer}`),
  ]);
  return { order: id, customer: customer.name, dishes: dishes.map((d: any) => d.name), payment: payment.status };
}

// The same, but a page that still works when a service it only decorates with is down: the payment status
// shows as unknown instead of the whole page failing. The order itself is still required.
export async function pageDegrading(u: Urls, id: number) {
  const order = await get(`${u.orders}/orders/${id}`);
  const optional = (p: Promise<any>) => p.catch(() => null);
  const [dishes, payment, customer] = await Promise.all([
    optional(get(`${u.menu}/dishes?ids=${order.dishes.join(",")}`)),
    optional(get(`${u.payments}/payments/${id}`)),
    optional(get(`${u.customers}/customers/${order.customer}`)),
  ]);
  return {
    order: id,
    customer: customer?.name ?? null,
    dishes: dishes?.map((d: any) => d.name) ?? order.dishes.map((d: number) => `dish ${d}`),
    payment: payment?.status ?? "unknown",
  };
}
