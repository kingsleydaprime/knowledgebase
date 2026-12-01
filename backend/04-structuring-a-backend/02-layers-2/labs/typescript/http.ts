// The controller: HTTP in, HTTP out. It calls the service and turns domain errors into status codes.
import { EmptyOrderError, SoldOutError, TooManyPlatesError, type Line, type OrdersService } from "./orders.ts";

export type HttpRequest = { customer: string; body: { lines?: Line[] } };
export type HttpResponse = { status: number; body: unknown };

export function makeOrdersController(service: OrdersService) {
  return {
    create(req: HttpRequest): HttpResponse {
      try {
        const order = service.place(req.customer, req.body.lines ?? []);
        return { status: 201, body: { id: order.id } };
      } catch (err) {
        if (err instanceof EmptyOrderError) return { status: 400, body: { error: err.message } };
        if (err instanceof TooManyPlatesError) return { status: 422, body: { error: err.message } };
        if (err instanceof SoldOutError) return { status: 409, body: { error: err.message, dish: err.dish } };
        throw err; // anything else is a bug: let the framework turn it into a 500
      }
    },
  };
}
