import express from "express";
import { menuRouter } from "./menu/menu.routes.ts";
import { ordersRouter } from "./orders/orders.routes.ts";
import { logRequests } from "./shared/log-requests.ts";
import { notFound } from "./shared/not-found.ts";
import { errorHandler } from "./shared/error-handler.ts";

export function createApp() {
  const app = express();
  app.use(logRequests);
  app.use(express.json());
  app.use("/menu", menuRouter);
  app.use("/orders", ordersRouter);
  app.use(notFound);
  app.use(errorHandler);
  return app;
}
