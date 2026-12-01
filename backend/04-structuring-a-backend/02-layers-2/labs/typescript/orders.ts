// The service and the repository for Mama Put's orders. Nothing in this file knows what HTTP is.
export type Line = { dish: string; plates: number };
export type Order = { id: number; customer: string; lines: Line[] };

// ---- domain errors: the business's words, not HTTP's ----
export class EmptyOrderError extends Error {}
export class TooManyPlatesError extends Error {}
export class SoldOutError extends Error {
  dish: string;
  constructor(dish: string) {
    super(`sold out: ${dish}`);
    this.dish = dish;
  }
}

// ---- repository: the only code that knows where orders and pots are kept ----
export interface OrdersRepository {
  platesLeft(dish: string): number;
  take(dish: string, plates: number): void;
  create(customer: string, lines: Line[]): Order;
}

export function inMemoryRepository(pots: Record<string, number>): OrdersRepository {
  const orders: Order[] = [];
  return {
    platesLeft: (dish) => pots[dish] ?? 0,
    take: (dish, plates) => {
      pots[dish] -= plates;
    },
    create: (customer, lines) => {
      const order = { id: orders.length + 1, customer, lines };
      orders.push(order);
      return order;
    },
  };
}

// ---- service: the business rules ----
export const MAX_PLATES = 10;
export type OrdersService = ReturnType<typeof makeOrdersService>;

export function makeOrdersService(repo: OrdersRepository) {
  return {
    place(customer: string, lines: Line[]): Order {
      if (lines.length === 0) throw new EmptyOrderError("an order needs at least one dish");
      for (const line of lines) {
        if (line.plates > MAX_PLATES) throw new TooManyPlatesError(`at most ${MAX_PLATES} plates of one dish`);
      }
      for (const line of lines) {
        if (repo.platesLeft(line.dish) < line.plates) throw new SoldOutError(line.dish);
      }
      for (const line of lines) repo.take(line.dish, line.plates);
      return repo.create(customer, lines);
    },
  };
}
