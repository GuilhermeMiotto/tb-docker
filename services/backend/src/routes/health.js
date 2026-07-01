const express = require("express");
const db = require("../db");
const cache = require("../cache");

const router = express.Router();

router.get("/health", async (_req, res) => {
  const checks = { status: "ok", services: {} };
  let httpStatus = 200;

  try {
    await db.ping();
    checks.services.database = "up";
  } catch {
    checks.services.database = "down";
    httpStatus = 503;
  }

  try {
    await cache.ping();
    checks.services.redis = "up";
  } catch {
    checks.services.redis = "down";
    httpStatus = 503;
  }

  if (httpStatus !== 200) {
    checks.status = "degraded";
  }

  res.status(httpStatus).json(checks);
});

module.exports = router;
