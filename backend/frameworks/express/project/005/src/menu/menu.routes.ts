import express from "express";
import type { Request, Response, NextFunction } from "express";
import { menuService } from "./menu.service.ts";
import { kitchenOnly } from "../shared/kitchen-only.ts";

export const menuRouter = express.Router();

async function loadDish(req: Request, res: Response, next: NextFunction) {
  const dish = await menuService.get(String(req.params.id));
  if (!dish) {
    res.status(404).json({ error: "Dish not found" });
    return;
  }
  res.locals.dish = dish;
  next();
}

menuRouter.get("/", async (req, res) => {
  res.json(await menuService.list(req.query.available === "true"));
});

menuRouter.get("/:id", loadDish, (req, res) => {
  res.json(res.locals.dish);
});

menuRouter.post("/", kitchenOnly, async (req, res) => {
  const dish = await menuService.add(req.body);
  res.status(201).location(`/menu/${dish.id}`).json(dish);
});

menuRouter.patch("/:id", kitchenOnly, loadDish, async (req, res) => {
  res.json(await menuService.change(req.params.id, req.body));
});

menuRouter.delete("/:id", kitchenOnly, loadDish, async (req, res) => {
  await menuService.remove(req.params.id);
  res.sendStatus(204);
});
