import express from "express";
import type { Request, Response, NextFunction } from "express";

type Dish = {
  id: string;
  name: string;
  priceNaira: number;
  available: boolean;
};

const dishes: Dish[] = [
  { id: "1", name: "Jollof rice", priceNaira: 1500, available: true },
  { id: "2", name: "Beans and plantain", priceNaira: 1200, available: true },
  { id: "3", name: "Pounded yam and egusi", priceNaira: 2500, available: false },
];
let nextId = 4;

type Order = {
  id: string;
  dishId: string;
  quantity: number;
  status: string;
};

const orders: Order[] = [];
let nextOrderId = 1;

const app = express();

function logRequests(req: Request, res: Response, next: NextFunction) {
  const started = Date.now();
  res.on("finish", () => {
    const ms = Date.now() - started;
    console.log(`${req.method} ${req.originalUrl} → ${res.statusCode} (${ms} ms)`);
  });
  next();
}

app.use(logRequests);
app.use(express.json());

function loadDish(req: Request, res: Response, next: NextFunction) {
  const dish = dishes.find((d) => d.id === req.params.id);
  if (!dish) {
    res.status(404).json({ error: "Dish not found" });
    return;
  }
  res.locals.dish = dish;
  next();
}

function loadOrder(req: Request, res: Response, next: NextFunction) {
  const order = orders.find((o) => o.id === req.params.id);
  if (!order) {
    res.status(404).json({ error: "Order not found" });
    return;
  }
  res.locals.order = order;
  next();
}

function kitchenOnly(req: Request, res: Response, next: NextFunction) {
  if (req.header("X-Staff-Key") !== "jollof123") {
    res.status(401).json({ error: "Kitchen staff only" });
    return;
  }
  next();
}

const menuRouter = express.Router();

menuRouter.get("/", (req, res) => {
  if (req.query.available === "true") {
    res.json(dishes.filter((d) => d.available));
    return;
  }
  res.json(dishes);
});

menuRouter.get("/specials", (req, res) => {
  res.json(dishes.filter((d) => d.priceNaira < 1500));
});

menuRouter.get("/:id", loadDish, (req, res) => {
  res.json(res.locals.dish);
});

menuRouter.post("/", kitchenOnly, (req, res) => {
  const { name, priceNaira } = req.body;
  const dish: Dish = {
    id: String(nextId++),
    name,
    priceNaira,
    available: true,
  };
  dishes.push(dish);
  res.status(201).location(`/menu/${dish.id}`).json(dish);
});

menuRouter.patch("/:id", kitchenOnly, loadDish, (req, res) => {
  const dish = res.locals.dish as Dish;
  if (req.body.name !== undefined) dish.name = req.body.name;
  if (req.body.priceNaira !== undefined) dish.priceNaira = req.body.priceNaira;
  if (req.body.available !== undefined) dish.available = req.body.available;
  res.json(dish);
});

menuRouter.delete("/:id", kitchenOnly, loadDish, (req, res) => {
  const dish = res.locals.dish as Dish;
  dishes.splice(dishes.indexOf(dish), 1);
  res.sendStatus(204);
});

app.use("/menu", menuRouter);

const ordersRouter = express.Router();

ordersRouter.post("/", (req, res) => {
  const { dishId, quantity } = req.body;
  const dish = dishes.find((d) => d.id === dishId);
  if (!dish) {
    res.status(404).json({ error: "Dish not found" });
    return;
  }
  const order: Order = {
    id: String(nextOrderId++),
    dishId,
    quantity,
    status: "pending",
  };
  orders.push(order);
  res.status(201).location(`/orders/${order.id}`).json(order);
});

ordersRouter.get("/:id", loadOrder, (req, res) => {
  res.json(res.locals.order);
});

ordersRouter.patch("/:id/status", loadOrder, (req, res) => {
  const order = res.locals.order as Order;
  order.status = req.body.status;
  res.json(order);
});

app.use("/orders", ordersRouter);

app.use((req, res) => {
  res.status(404).json({ error: "Not found" });
});

app.use((err: Error, req: Request, res: Response, next: NextFunction) => {
  console.error(err);
  res.status(500).json({ error: "Something went wrong" });
});

app.listen(3000, () => console.log("Mama Put API on http://localhost:3000"));
