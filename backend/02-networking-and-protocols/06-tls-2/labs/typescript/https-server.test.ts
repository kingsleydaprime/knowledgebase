import { test } from "node:test";
import assert from "node:assert/strict";
import https from "node:https";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { startHttps } from "./https-server.ts";

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "tls-lab-"));
const key = path.join(dir, "key.pem");
const cert = path.join(dir, "cert.pem");
// The same command the lesson runs: a self-signed certificate for localhost.
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
  "-nodes", "-keyout", key, "-out", cert, "-days", "30", "-subj", "/CN=localhost",
  "-addext", "subjectAltName=DNS:localhost"], { stdio: "ignore" });

function get(port: number, ca?: Buffer): Promise<{ status: number; body: string; hsts?: string }> {
  return new Promise((resolve, reject) => {
    const req = https.get({ host: "127.0.0.1", servername: "localhost", port, path: "/", ca }, (res) => {
      let body = "";
      res.on("data", (d) => (body += d));
      res.on("end", () => resolve({ status: res.statusCode!, body, hsts: res.headers["strict-transport-security"] as string }));
    });
    req.on("error", reject);
  });
}

test("serves HTTPS to a client that trusts the certificate", async () => {
  const server = startHttps(key, cert, 0);
  await once(server, "listening");
  const { port } = server.address() as AddressInfo;
  const res = await get(port, fs.readFileSync(cert));
  assert.equal(res.status, 200);
  assert.equal(JSON.parse(res.body).tls, "TLSv1.3");
  assert.match(res.hsts!, /max-age=31536000/);
  server.close();
});

test("a client that doesn't trust it refuses to talk", async () => {
  const server = startHttps(key, cert, 0);
  await once(server, "listening");
  const { port } = server.address() as AddressInfo;
  await assert.rejects(get(port), (e: NodeJS.ErrnoException) => e.code === "DEPTH_ZERO_SELF_SIGNED_CERT");
  server.close();
});
