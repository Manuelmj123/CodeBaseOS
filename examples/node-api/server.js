const express = require("express");

const app = express();

app.get("/", (req, res) => {
  res.json({ message: "Hello from example Node API" });
});

app.listen(3000, () => {
  console.log("Example Node API running on port 3000");
});