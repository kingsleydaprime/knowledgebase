import express from "express";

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
app.use(express.json());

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

menuRouter.get("/:id", (req, res) => {
  const dish = dishes.find((d) => d.id === req.params.id);
  if (!dish) {
    res.status(404).json({ error: "Dish not found" });
    return;
  }
  res.json(dish);
});

menuRouter.post("/", (req, res) => {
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

menuRouter.patch("/:id", (req, res) => {
  const dish = dishes.find((d) => d.id === req.params.id);
  if (!dish) {
    res.status(404).json({ error: "Dish not found" });
    return;
  }
  if (req.body.name !== undefined) dish.name = req.body.name;
  if (req.body.priceNaira !== undefined) dish.priceNaira = req.body.priceNaira;
  if (req.body.available !== undefined) dish.available = req.body.available;
  res.json(dish);
});

menuRouter.delete("/:id", (req, res) => {
  const index = dishes.findIndex((d) => d.id === req.params.id);
  if (index === -1) {
    res.status(404).json({ error: "Dish not found" });
    return;
  }
  dishes.splice(index, 1);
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

ordersRouter.get("/:id", (req, res) => {
  const order = orders.find((o) => o.id === req.params.id);
  if (!order) {
    res.status(404).json({ error: "Order not found" });
    return;
  }
  res.json(order);
});

ordersRouter.patch("/:id/status", (req, res) => {
  const order = orders.find((o) => o.id === req.params.id);
  if (!order) {
    res.status(404).json({ error: "Order not found" });
    return;
  }
  order.status = req.body.status;
  res.json(order);
});

app.use("/orders", ordersRouter);

app.listen(3000, () => console.log("Mama Put API on http://localhost:3000"));
