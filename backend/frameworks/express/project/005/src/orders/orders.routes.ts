import express from "express";
import { ordersService } from "./orders.service.ts";

export const ordersRouter = express.Router();

ordersRouter.post("/", async (req, res) => {
  const result = await ordersService.place(req.body.dishId, req.body.quantity);
  if (!result.ok) {
    const status = result.reason === "dish-not-found" ? 404 : 422;
    res.status(status).json({ error: result.reason });
    return;
  }
  res.status(201).location(`/orders/${result.order.id}`).json(result.order);
});
