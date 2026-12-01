// A second way in: the WhatsApp bot's messages, from a queue. Same service, its own way of answering.
import { EmptyOrderError, SoldOutError, TooManyPlatesError, type Line, type OrdersService } from "./orders.ts";

export type BotMessage = { phone: string; lines: Line[] };
export type Outcome = "ack" | "retry" | "dead-letter";

export function makeBotHandler(service: OrdersService) {
  return (message: BotMessage): Outcome => {
    try {
      service.place(message.phone, message.lines);
      return "ack"; // done: remove the message from the queue
    } catch (err) {
      if (err instanceof SoldOutError) return "retry"; // a new pot may be cooked soon
      if (err instanceof EmptyOrderError || err instanceof TooManyPlatesError) return "dead-letter"; // retrying won't help
      throw err;
    }
  };
}
