const http = require("http");

const PORT = process.env.PORT || 3000;

const req = http.request(
  { hostname: "127.0.0.1", port: PORT, path: "/health", timeout: 3000 },
  (res) => {
    if (res.statusCode === 200) {
      process.exit(0);
    } else {
      console.error(`Health check returned status ${res.statusCode}`);
      process.exit(1);
    }
  }
);

req.on("error", (err) => {
  console.error("Health check request failed:", err.message);
  process.exit(1);
});

req.on("timeout", () => {
  console.error("Health check request timed out");
  req.destroy();
  process.exit(1);
});

req.end();
