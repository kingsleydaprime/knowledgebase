// Take real screenshots of our own lab pages, with no window on the screen. Needs Firefox, Node and ImageMagick.
//
// A script imports `withFirefox`, starts a lab's server with `serve`, and then clicks, types and takes pictures.
// Firefox runs with a new, empty profile that is deleted afterwards, so nobody's tabs, bookmarks or history can show.
// Everything started here is stopped at the end, also after an error, and that is checked.
// See scripts/screenshots/webassembly.mjs for an example.
import assert from "node:assert/strict";
import { execFileSync, spawn } from "node:child_process";
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import net from "node:net";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";

const SCALE = 2;            // two dots for each point, so the text stays sharp on a phone
const MAX_BYTES = 100_000;  // EruditeMe ships every picture in the vault

const PREFS = {
  "marionette.port": 0,
  "remote.prefs.recommended": false,  // behave like a normal Firefox, for example with file:// addresses
  "layout.css.devPixelsPerPx": String(SCALE),
  "browser.startup.page": 0,
  "browser.startup.homepage_override.mstone": "ignore",
  "startup.homepage_welcome_url": "about:blank",
  "browser.aboutwelcome.enabled": false,
  "browser.newtabpage.enabled": false,
  "datareporting.policy.dataSubmissionEnabled": false,
  "toolkit.telemetry.enabled": false,
  "app.normandy.enabled": false,
  "app.update.enabled": false,
  "ui.systemUsesDarkTheme": 0,
  "layout.css.prefers-color-scheme.content-override": 1,
  "devtools.theme": "light",
  "devtools.toolbox.host": "bottom",
  "devtools.toolbox.zoomValue": "1.3",
  "devtools.webconsole.input.editorOnboarding": false,
  "devtools.webconsole.sidebarToggle": false,
};

const running = (child) => child.exitCode === null && child.signalCode === null;

async function until(what, check, seconds = 20) {
  for (let i = 0; i < seconds * 10; i++) {
    const found = await check();
    if (found) return found;
    await sleep(100);
  }
  throw new Error(`waited ${seconds} seconds for ${what}`);
}

/** Firefox's own remote control, Marionette: messages of the form `length:json`. */
async function connect(port) {
  const socket = net.connect(port, "127.0.0.1");
  const waiting = new Map();
  let held = Buffer.alloc(0);
  let id = 0;
  let greet;
  const greeted = new Promise((resolve) => (greet = resolve));
  socket.on("data", (data) => {
    held = Buffer.concat([held, data]);
    for (;;) {
      const colon = held.indexOf(":");
      const end = colon + 1 + Number(held.subarray(0, colon));
      if (colon < 0 || held.length < end) return;
      const message = JSON.parse(held.subarray(colon + 1, end));
      held = held.subarray(end);
      if (!Array.isArray(message)) { greet(); continue; }
      const [, number, error, result] = message;
      const { resolve, reject } = waiting.get(number);
      waiting.delete(number);
      error ? reject(new Error(`${error.error}: ${error.message}`)) : resolve(result);
    }
  });
  const fail = (error) => { for (const { reject } of waiting.values()) reject(error); waiting.clear(); };
  socket.on("error", fail);
  socket.on("close", () => fail(new Error("Firefox closed the connection")));
  await greeted;
  const send = (name, params = {}) => new Promise((resolve, reject) => {
    waiting.set(++id, { resolve, reject });
    const body = Buffer.from(JSON.stringify([0, id, name, params]));
    socket.write(Buffer.concat([Buffer.from(`${body.length}:`), body]));
  });
  return { send, close: () => socket.destroy() };
}

export async function withFirefox(out, work) {
  const temp = mkdtempSync(join(tmpdir(), "screenshots-"));
  const profile = join(temp, "profile");
  mkdirSync(profile);
  writeFileSync(join(profile, "user.js"),
    Object.entries(PREFS).map(([k, v]) => `user_pref(${JSON.stringify(k)}, ${JSON.stringify(v)});\n`).join(""));
  const servers = [];
  let copies = 0;
  // MOZ_REMOTE_ALLOW_SYSTEM_ACCESS lets this one Firefox show its developer tools to us.
  const firefox = spawn("firefox", ["--headless", "--no-remote", "--profile", profile, "--marionette"],
    { stdio: "ignore", env: { ...process.env, MOZ_REMOTE_ALLOW_SYSTEM_ACCESS: "1" } });
  let link;
  try {
    const portFile = join(profile, "MarionetteActivePort");
    const port = await until("Firefox to start", () => existsSync(portFile) && Number(readFileSync(portFile, "utf8")));
    link = await connect(port);
    const { send } = link;
    await send("WebDriver:NewSession");

    const find = async (css) => Object.values((await send("WebDriver:FindElement", { using: "css selector", value: css })).value)[0];
    const inWindow = async (script, args = []) => {
      await send("Marionette:SetContext", { value: "chrome" });
      try {
        const { value } = await send("WebDriver:ExecuteAsyncScript", {
          args, sandbox: "system",
          script: `const done = arguments[arguments.length - 1]; const args = [...arguments];
            (async () => { ${script} })().then((v) => done({ v }), (e) => done({ e: String(e) }));`,
        });
        if (value.e) throw new Error(value.e);
        return value.v;
      } finally {
        await send("Marionette:SetContext", { value: "content" });
      }
    };

    const page = {
      /** A copy of a lab folder that we may break. `change` is [file, from, to], then `commands` run in the copy. */
      copy(lab, changes = [], commands = []) {
        const folder = join(temp, `copy${++copies}`);
        cpSync(lab, folder, { recursive: true });
        for (const [file, from, to] of changes) {
          const text = readFileSync(join(folder, file), "utf8");
          assert.equal(text.split(from).length, 2, `${file} must have ${JSON.stringify(from)} exactly once`);
          writeFileSync(join(folder, file), text.replace(from, () => to));
        }
        for (const [command, ...args] of commands) execFileSync(command, args, { cwd: folder, stdio: "pipe" });
        return folder;
      },
      /** Start the lab's own serve.mjs on a free port, and return its address. */
      async serve(folder) {
        const child = spawn(process.execPath, ["serve.mjs", "0"], { cwd: folder, stdio: ["ignore", "pipe", "inherit"] });
        let said = "";
        child.stdout.on("data", (data) => (said += data));
        const server = { child, port: 0 };
        servers.push(server);
        const address = await until("the server", () => said.match(/http:\/\/localhost:(\d+)/));
        server.port = Number(address[1]);
        return address[0];
      },
      size: (width, height) => send("WebDriver:SetWindowRect", { width, height }),
      open: (address) => send("WebDriver:Navigate", { url: address }),
      async type(css, text) {
        const id = await find(css);
        await send("WebDriver:ElementClear", { id });
        await send("WebDriver:ElementSendKeys", { id, text: String(text) });
      },
      click: async (css) => send("WebDriver:ElementClick", { id: await find(css) }),
      /** Wait until the element shows `wanted` (a text or a pattern), and return what it shows. */
      async shows(css, wanted, seconds = 5) {
        let text;
        const fits = () => (wanted instanceof RegExp ? wanted.test(text) : text === wanted);
        try {
          await until("the text", async () => {
            text = (await send("WebDriver:GetElementText", { id: await find(css) })).value;
            return fits();
          }, seconds);
        } catch {
          throw new Error(`${css} shows ${JSON.stringify(text)}, but we wanted ${wanted}`);
        }
        return text;
      },
      /** Open the developer tools at the bottom, on "webconsole", "jsdebugger", "netmonitor"... */
      async tools(panel, height = 260) {
        await inWindow(`
          Services.prefs.setIntPref("devtools.toolbox.footer.height", args[1]);
          const { require } = ChromeUtils.importESModule("resource://devtools/shared/loader/Loader.sys.mjs");
          const { gDevTools } = require("devtools/client/framework/devtools");
          await gDevTools.showToolboxForTab(gBrowser.selectedTab, { toolId: args[0] });
          return null;`, [panel, height]);
        await sleep(1500);
      },
      /** The text of the messages in the console, as Firefox shows them. */
      consoleText: () => inWindow(`
        const { require } = ChromeUtils.importESModule("resource://devtools/shared/loader/Loader.sys.mjs");
        const { gDevTools } = require("devtools/client/framework/devtools");
        const box = await gDevTools.showToolboxForTab(gBrowser.selectedTab, { toolId: "webconsole" });
        const doc = box.getCurrentPanel().hud.ui.window.document;
        return [...doc.querySelectorAll(".message")].map((m) => m.textContent).join("\\n");`),
      async closeTools() {
        await inWindow(`
          const { require } = ChromeUtils.importESModule("resource://devtools/shared/loader/Loader.sys.mjs");
          const { gDevTools } = require("devtools/client/framework/devtools");
          await gDevTools.closeToolboxForTab(gBrowser.selectedTab);
          return null;`);
      },
      /** Save a picture of the page, or of the developer tools. The empty space around it is cut off. */
      async picture(name, { tools = false } = {}) {
        let part = [];
        if (tools) {
          const top = await inWindow(`
            const { require } = ChromeUtils.importESModule("resource://devtools/shared/loader/Loader.sys.mjs");
            const { gDevTools } = require("devtools/client/framework/devtools");
            const box = await gDevTools.showToolboxForTab(gBrowser.selectedTab);
            return box.win.browsingContext.embedderElement.getBoundingClientRect().top;`);
          part = ["-crop", `+0+${Math.round(top * SCALE)}`, "+repage"];
          await send("Marionette:SetContext", { value: "chrome" });
        }
        const { value } = await send("WebDriver:TakeScreenshot", { full: false });
        await send("Marionette:SetContext", { value: "content" });
        const raw = join(temp, "raw.png");
        const file = join(out, name);
        writeFileSync(raw, Buffer.from(value, "base64"));
        mkdirSync(out, { recursive: true });
        execFileSync("magick", [raw, ...part, "-bordercolor", "white", "-border", "1", "-trim", "+repage", "-border", "28",
          "-bordercolor", "#9aa5b1", "-border", "2", "-strip", "-colors", "64", `PNG8:${file}`]);
        const { size } = statSync(file);
        assert.ok(size < MAX_BYTES, `${name} is ${size} bytes, too big`);
        console.log(`${name}: ${size} bytes, ${execFileSync("magick", ["identify", "-format", "%wx%h", file])}`);
      },
    };
    await work(page);
  } finally {
    if (link) {
      await link.send("Marionette:Quit", { flags: ["eForceQuit"] }).catch(() => {});
      link.close();
    }
    await until("Firefox to stop", () => !running(firefox), 10).catch(() => firefox.kill("SIGKILL"));
    for (const { child } of servers) child.kill();
    await until("everything to stop", () => !running(firefox) && servers.every(({ child }) => !running(child)), 10);
    for (const { port } of servers.filter((server) => server.port)) {
      await assert.rejects(fetch(`http://127.0.0.1:${port}/`), `port ${port} still answers`);
    }
    rmSync(temp, { recursive: true, force: true });
    console.log(`stopped: Firefox and ${servers.length} server(s)`);
  }
}
