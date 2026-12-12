import express from "express";

const app = express();

app.get("/", (req, res) => {
  res.send("Mama Put is open!");
});

app.get("/menu", (req, res) => {
  res.json([
    { id: "1", name: "Jollof rice", priceNaira: 1500 },
    { id: "2", name: "Beans and plantain", priceNaira: 1200 },
  ]);
});

const port = 3000;
app.listen(port, () => {
  console.log(`Mama Put API listening on http://localhost:${port}`);
});
