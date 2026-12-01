// Moving Mama Put's payments out of the monolith a little at a time: the strangler fig.
// A setting says what percentage of customers go to the new payments service; the rest stay on the old path.
export type Route = "monolith" | "payments-service";

// Every customer gets a fixed bucket from 0 to 99, so the same customer always takes the same path.
export function bucket(customerId: string): number {
  let h = 0;
  for (const ch of customerId) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return h % 100;
}

export function routePayment(customerId: string, percentOnNew: number): Route {
  return bucket(customerId) < percentOnNew ? "payments-service" : "monolith";
}
