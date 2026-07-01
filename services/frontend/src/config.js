// Shared configuration loader.
// Reads from environment variables with sensible defaults.

const config = {
  port: parseInt(process.env.PORT, 10) || 3000,
  backendUrl: process.env.BACKEND_URL || "http://localhost:3001",
  nodeEnv: process.env.NODE_ENV || "development",
};

module.exports = config;
