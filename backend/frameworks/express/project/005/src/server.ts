import { createApp } from "./app.ts";

const port = 3000;
createApp().listen(port, () => {
  console.log(`Mama Put API on http://localhost:${port}`);
});
