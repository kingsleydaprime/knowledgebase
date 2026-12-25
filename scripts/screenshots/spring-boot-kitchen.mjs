// The kitchen page of Spring Boot lesson 051 in a real Firefox. The app has to run already, with orders 1 and 2 paid
// and ready, and with a cook who can log in:
//
//     node scripts/screenshots/spring-boot-kitchen.mjs http://localhost:8080 cook@example.com PASSWORD
//
// Every step is checked before the picture is taken. If a third order appears later, the page must show it by itself.
import { withFirefox } from "./firefox.mjs";

const [address, email, password] = process.argv.slice(2);
const token = async () => (await (await fetch(`${address}/auth/login`, {
  method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }),
})).json()).data.accessToken;

async function setStatus(bearer, order, status) {
  const answer = await fetch(`${address}/orders/${order}/status`, {
    method: "PATCH", headers: { "Content-Type": "application/json", Authorization: `Bearer ${bearer}` },
    body: JSON.stringify({ status }),
  });
  if (!answer.ok) throw new Error(`order ${order}: ${answer.status}`);
}

await withFirefox("backend/images", async (page) => {
  const bearer = await token();
  await page.size(560, 420);
  await page.open(`${address}/kitchen.html`);
  await page.shows("#state", "Please log in.");
  await page.type("[name=email]", email);
  await page.type("[name=password]", password);
  await page.click("#login button");
  await page.shows("#state", "Connected");
  await setStatus(bearer, 1, "pending");
  await page.shows("#list", /^1: 2 × Jollof rice/);
  await setStatus(bearer, 2, "pending");
  await page.shows("#list", /^1: 2 × Jollof rice[^]*2: 1 × /);
  await page.picture("sb9-kitchen-page.png");
  await page.click("#list li button");
  await page.shows("#list", /^2: 1 × /);
  if (process.argv[5]) {   // whoever started us stops the app now, and starts it again
    console.log("RESTART NOW");
    await page.shows("#state", "Not connected. Trying again…", 15);
    await page.shows("#state", "Connected", 60);
    await page.shows("#list", /^2: 1 × /);
    console.log("the page came back by itself");
  }
});
