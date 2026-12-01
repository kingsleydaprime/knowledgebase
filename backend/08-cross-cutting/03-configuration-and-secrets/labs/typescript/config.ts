export type Env = Record<string, string | undefined>;
export type Config = Readonly<{
  port: number;
  databaseUrl: string;
  logLevel: "debug" | "info" | "warn" | "error";
  paymentSecret: string;
  flags: Readonly<Record<string, boolean>>;
}>;
const LEVELS = ["debug", "info", "warn", "error"] as const;

// Read every setting once, when the server starts, and refuse to start with a list of every problem.
// The rest of the code is handed this Config; nothing else reads the environment.
export function loadConfig(env: Env): Config {
  const problems: string[] = [];
  const port = Number(env.PORT ?? "8080");
  if (!Number.isInteger(port) || port < 1 || port > 65535) problems.push("PORT must be a whole number from 1 to 65535");
  const databaseUrl = env.DATABASE_URL ?? "";
  if (!/^postgres(ql)?:\/\/[^/]+\/\w+/.test(databaseUrl)) problems.push("DATABASE_URL must look like postgres://user:password@host/database");
  const logLevel = env.LOG_LEVEL ?? "info";
  if (!(LEVELS as readonly string[]).includes(logLevel)) problems.push(`LOG_LEVEL must be one of ${LEVELS.join(", ")}`);
  const paymentSecret = env.PAYMENT_SECRET ?? "";
  if (!/^mp_(test|live)_\w{24,}$/.test(paymentSecret)) problems.push("PAYMENT_SECRET must be a secret key, mp_test_… or mp_live_…");
  const flags = Object.fromEntries(Object.entries(env).filter(([k]) => k.startsWith("FLAG_")).map(([k, v]) => [k.slice(5).toLowerCase(), v === "on"]));
  if (problems.length) throw new Error("Refusing to start:\n  " + problems.join("\n  "));
  return Object.freeze({ port, databaseUrl, logLevel: logLevel as Config["logLevel"], paymentSecret, flags: Object.freeze(flags) });
}

// For the startup log line and crash reports: secrets by name, and the password inside a URL, are hidden.
const SECRET_NAME = /SECRET|PASSWORD|TOKEN|KEY/i;
export function redact(values: Record<string, unknown>): Record<string, unknown> {
  return Object.fromEntries(Object.entries(values).map(([k, v]) => [k,
    SECRET_NAME.test(k) ? "[hidden]" :
    typeof v === "string" ? v.replace(/(\/\/[^:/@]+:)[^@]+@/, "$1[hidden]@") :
    v && typeof v === "object" && !Array.isArray(v) ? redact(v as Record<string, unknown>) : v]));
}

// Release flags must have a removal date; list the ones past it, so a check before each deploy can fail.
export type Flag = { name: string; kind: "release" | "ops" | "experiment"; removeBy?: string };
export const overdueFlags = (flags: Flag[], today: string) =>
  flags.filter((f) => f.kind === "release" && (!f.removeBy || f.removeBy < today)).map((f) => f.name);
