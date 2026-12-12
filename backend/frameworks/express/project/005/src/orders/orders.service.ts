import { ordersRepository } from "./orders.repository.ts";
import { menuService } from "../menu/menu.service.ts";
import type { Order } from "./orders.types.ts";

type PlaceOrderResult =
  | { ok: true; order: Order }
  | { ok: false; reason: "dish-not-found" | "dish-unavailable" | "bad-quantity" };

export const ordersService = {
  async place(dishId: string, quantity: number): Promise<PlaceOrderResult> {
    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 20) {
      return { ok: false, reason: "bad-quantity" };
    }
    const dish = await menuService.get(dishId);
    if (!dish) return { ok: false, reason: "dish-not-found" };
    if (!dish.available) return { ok: false, reason: "dish-unavailable" };

    const order = await ordersRepository.create({
      dishId,
      quantity,
      totalNaira: dish.priceNaira * quantity,
      status: "pending",
    });
    return { ok: true, order };
  },

  get(id: string) {
    return ordersRepository.findById(id);
  },
};
