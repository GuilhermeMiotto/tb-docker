const express = require("express");
const config = require("./config");
const healthRoutes = require("./routes/health");
const itemRoutes = require("./routes/items");

const app = express();

app.use(express.json());
app.use(healthRoutes);
app.use("/api", itemRoutes);

app.listen(config.port, "0.0.0.0", () => {
  console.log(
    `Backend running on port ${config.port} [${config.nodeEnv}]`,
  );
});
