// Vercel function: tells the login page whether a token is valid.
const { configured, findUser } = require("./_auth");

module.exports = (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  if (!configured()) return res.status(500).json({ error: "Server is not configured" });
  const name = findUser((req.body || {}).token);
  if (!name) return res.status(401).json({ error: "Wrong token" });
  return res.status(200).json({ name });
};
