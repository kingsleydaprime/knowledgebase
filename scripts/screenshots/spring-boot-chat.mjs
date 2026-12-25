// The chat page of Spring Boot lessons 052 and 053 in a real Firefox. The app has to run already, with an order whose
// customer and rider can both log in:
//
//     node scripts/screenshots/spring-boot-chat.mjs http://localhost:8080 ORDER ada@example.com tunde@example.com PASSWORD
//
// Ada sits at the page, and Tunde writes from here. With an extra word at the end, whoever started us stops the app at
// "STOP NOW" and starts it again at "START NOW". Ada's message from in between must arrive once.
import { withFirefox } from "./firefox.mjs";

const [address, order, adas, tundes, password, restart] = process.argv.slice(2);
const path = `/orders/${order}/chat`;
const heard = [];   // by Tunde
const sleep = (millis) => new Promise((done) => setTimeout(done, millis));

async function post(where, body, token) {
  const answer = await fetch(address + where, {
    method: "POST", body: JSON.stringify(body),
    headers: { "Content-Type": "application/json", ...(token && { Authorization: `Bearer ${token}` }) },
  });
  if (!answer.ok) throw new Error(`${where}: ${answer.status}`);
  return (await answer.json()).data;
}

async function tunde() {
  const { accessToken } = await post("/auth/login", { email: tundes, password });
  const { ticket } = await post("/stream-tickets", { path }, accessToken);
  const socket = new WebSocket(`${address.replace("http", "ws")}${path}?ticket=${ticket}`);
  socket.onmessage = (event) => { const message = JSON.parse(event.data); if (message.type === "message") heard.push(message.text); };
  await new Promise((done, failed) => { socket.onopen = done; socket.onerror = failed; });
  return socket;
}

await withFirefox("backend/images", async (page) => {
  let socket = await tunde();
  const say = (body) => socket.send(JSON.stringify(body));
  await page.size(560, 520);
  await page.open(`${address}/chat.html?order=${order}`);
  await page.type("[name=email]", adas);
  await page.type("[name=password]", password);
  await page.click("#login button");
  await page.shows("#state", "Connected");
  say({ type: "send", clientId: "t1", text: "I'm at the gate. Is it the blue one?" });
  await page.shows("#list", /blue one/);
  await page.type("[name=text]", "Yes, the blue one <b>on the left</b>");
  await page.click("#write button");
  for (let i = 0; i < 50 && heard.length < 2; i++) await sleep(100);
  if (heard[1] !== "Yes, the blue one <b>on the left</b>") throw new Error(JSON.stringify(heard));   // it's kept now
  await sleep(300);
  say({ type: "send", clientId: "t2", text: "I see it. Two minutes!" });
  await page.shows("#list", /Two minutes!/);
  say({ type: "typing" });
  await page.shows("#state", "Writing…");
  await page.picture("sb9-chat-page.png");
  await page.shows("#state", "Connected", 10);
  if (restart) {
    console.log("STOP NOW");
    await page.shows("#state", "Not connected. Trying again…", 20);
    await page.type("[name=text]", "I'm coming down");
    await page.click("#write button");
    console.log("START NOW");
    await page.shows("#state", "Connected", 60);
    socket = await tunde();
    await sleep(1500);
    if (heard.filter((text) => text === "I'm coming down").length !== 1) throw new Error(JSON.stringify(heard));
    console.log("the page came back by itself, and its message arrived once");
  }
  socket.close();
});
