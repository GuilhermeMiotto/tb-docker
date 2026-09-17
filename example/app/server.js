const express = require("express");
const mysql = require("mysql2/promise");

const app = express();
const PORT = process.env.PORT || 3000;

let pool;

function createPool() {
  const requiredVars = ["DB_HOST", "DB_USER", "DB_PASSWORD", "DB_NAME"];
  const missing = requiredVars.filter((v) => !process.env[v]);
  if (missing.length > 0) {
    throw new Error(
      `Missing required environment variables: ${missing.join(", ")}`
    );
  }

  return mysql.createPool({
    host: process.env.DB_HOST,
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    database: process.env.DB_NAME,
    port: parseInt(process.env.DB_PORT || "3306", 10),
    waitForConnections: true,
    connectionLimit: 10,
    connectTimeout: 10000,
  });
}

app.get("/health", async (_req, res) => {
  try {
    const [rows] = await pool.query("SELECT 1 AS ok");
    if (rows[0].ok !== 1) {
      throw new Error("Unexpected health check query result");
    }
    res.status(200).json({ status: "healthy", db: "connected" });
  } catch (err) {
    console.error("Health check failed:", err.message);
    res.status(503).json({ status: "unhealthy", error: err.message });
  }
});

app.get("/", (_req, res) => {
  res.json({ message: "Docker error handling example is running" });
});

app.use((err, _req, res, _next) => {
  console.error("Unhandled error in request:", err.stack || err.message);
  res.status(500).json({ error: "Internal server error" });
});

function gracefulShutdown(signal) {
  console.log(`Received ${signal}. Shutting down gracefully...`);
  server.close(async () => {
    console.log("HTTP server closed.");
    try {
      if (pool) {
        await pool.end();
        console.log("Database pool closed.");
      }
    } catch (err) {
      console.error("Error closing database pool:", err.message);
      process.exit(1);
    }
    process.exit(0);
  });

  setTimeout(() => {
    console.error("Graceful shutdown timed out. Forcing exit.");
    process.exit(1);
  }, 10000);
}

let server;

async function main() {
  try {
    pool = createPool();
    await pool.query("SELECT 1");
    console.log("Database connection verified.");
  } catch (err) {
    console.error("Failed to connect to database:", err.message);
    process.exit(1);
  }

  server = app.listen(PORT, () => {
    console.log(`Server listening on port ${PORT}`);
  });

  server.on("error", (err) => {
    console.error("Server error:", err.message);
    process.exit(1);
  });
}

process.on("SIGTERM", () => gracefulShutdown("SIGTERM"));
process.on("SIGINT", () => gracefulShutdown("SIGINT"));

process.on("uncaughtException", (err) => {
  console.error("Uncaught exception:", err.stack || err.message);
  process.exit(1);
});

process.on("unhandledRejection", (reason) => {
  console.error("Unhandled promise rejection:", reason);
  process.exit(1);
});

main();
