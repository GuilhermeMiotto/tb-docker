const express = require("express");
const config = require("./config");

const app = express();

app.get("/health", (_req, res) => {
  res.json({ status: "ok" });
});

app.get("/", async (_req, res) => {
  try {
    const response = await fetch(`${config.backendUrl}/api/items`);
    const data = await response.json();
    const items = (data.data || [])
      .map((item) => `<li>${item.name}</li>`)
      .join("");

    res.send(`
      <!DOCTYPE html>
      <html lang="pt-BR">
      <head>
        <meta charset="UTF-8">
        <title>TB Docker</title>
        <style>
          body { font-family: sans-serif; max-width: 600px; margin: 2rem auto; }
          form { display: flex; gap: .5rem; margin-bottom: 1rem; }
          input { flex: 1; padding: .4rem; }
        </style>
      </head>
      <body>
        <h1>TB Docker - Items</h1>
        <form method="POST" action="/items">
          <input name="name" placeholder="New item name" required />
          <button type="submit">Add</button>
        </form>
        <ul>${items || "<li>No items yet</li>"}</ul>
        <p><small>Source: ${data.source}</small></p>
      </body>
      </html>
    `);
  } catch (err) {
    res.status(502).send(`<h1>Backend unavailable</h1><p>${err.message}</p>`);
  }
});

app.post("/items", express.urlencoded({ extended: false }), async (req, res) => {
  try {
    await fetch(`${config.backendUrl}/api/items`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: req.body.name }),
    });
    res.redirect("/");
  } catch (err) {
    res.status(502).send(`<h1>Backend unavailable</h1><p>${err.message}</p>`);
  }
});

app.listen(config.port, "0.0.0.0", () => {
  console.log(
    `Frontend running on port ${config.port} [${config.nodeEnv}]`,
  );
});
