// Shared configuration loader.
// Reads from environment variables with sensible defaults.

const config = {
  port: parseInt(process.env.PORT, 10) || 3001,
  db: {
    host: process.env.DB_HOST || "localhost",
    port: parseInt(process.env.DB_PORT, 10) || 3306,
    user: process.env.DB_USER || "root",
    password: process.env.DB_PASSWORD || "",
    database: process.env.DB_NAME || "app",
  },
  redis: {
    url: process.env.REDIS_URL || "redis://localhost:6379",
  },
  nodeEnv: process.env.NODE_ENV || "development",
};

module.exports = config;
