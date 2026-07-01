const express = require("express");
const db = require("../db");
const cache = require("../cache");

const router = express.Router();

router.get("/items", async (_req, res) => {
  try {
    const cached = await cache.cacheGet("items:all");
    if (cached) {
      return res.json({ source: "cache", data: cached });
    }

    const rows = await db.query("SELECT * FROM items ORDER BY id");
    await cache.cacheSet("items:all", rows, 30);
    res.json({ source: "database", data: rows });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

router.post("/items", async (req, res) => {
  const { name } = req.body;
  if (!name) {
    return res.status(400).json({ error: "name is required" });
  }

  try {
    const result = await db.query("INSERT INTO items (name) VALUES (?)", [
      name,
    ]);
    await cache.cacheDel("items:all");
    res.status(201).json({ id: result.insertId, name });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

module.exports = router;
