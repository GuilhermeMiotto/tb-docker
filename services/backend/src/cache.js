const { createClient } = require("redis");
const config = require("./config");

let client = null;

async function getClient() {
  if (!client) {
    client = createClient({ url: config.redis.url });
    client.on("error", (err) => console.error("Redis error:", err.message));
    await client.connect();
  }
  return client;
}

async function cacheGet(key) {
  const c = await getClient();
  const value = await c.get(key);
  return value ? JSON.parse(value) : null;
}

async function cacheSet(key, value, ttlSeconds = 60) {
  const c = await getClient();
  await c.set(key, JSON.stringify(value), { EX: ttlSeconds });
}

async function cacheDel(key) {
  const c = await getClient();
  await c.del(key);
}

async function ping() {
  const c = await getClient();
  const result = await c.ping();
  return result === "PONG";
}

module.exports = { getClient, cacheGet, cacheSet, cacheDel, ping };
