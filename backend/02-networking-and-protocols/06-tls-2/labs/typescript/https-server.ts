import https from "node:https";
import fs from "node:fs";
import type { TLSSocket } from "node:tls";

export function startHttps(keyPath: string, certPath: string, port = 8443): https.Server {
  const options = {
    key: fs.readFileSync(keyPath), // private: never commit it, never log it
    cert: fs.readFileSync(certPath), // public: sent to every client
    minVersion: "TLSv1.2" as const, // refuse the old, broken versions
  };
  const server = https.createServer(options, (req, res) => {
    // Tell browsers: only ever use HTTPS for this site, for the next year.
    res.setHeader("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
    res.setHeader("Content-Type", "application/json");
    const tls = (req.socket as TLSSocket).getProtocol();
    res.end(JSON.stringify({ menu: ["jollof", "suya"], tls }));
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startHttps("key.pem", "cert.pem").on("listening", () => console.log("https://localhost:8443"));
}
