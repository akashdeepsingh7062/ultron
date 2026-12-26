// Vercel function: keeps the Groq key on the server.
const { configured, findUser } = require("./_auth");

module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "POST only" });
  const { GROQ_API_KEY, GROQ_MODEL } = process.env;
  if (!GROQ_API_KEY || !configured()) return res.status(500).json({ error: "Server is not configured" });
  const { question, token, context } = req.body || {};
  if (!findUser(token)) return res.status(401).json({ error: "Wrong token" });
  if (typeof question !== "string" || !question.trim() || question.length > 2000)
    return res.status(400).json({ error: "Invalid question" });
  try {
    const r = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST",
      headers: { Authorization: `Bearer ${GROQ_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        model: GROQ_MODEL || "openai/gpt-oss-20b",
        max_completion_tokens: 1024,
        reasoning_effort: "low",
        messages: [
          { role: "system", content: "You are Ultron, a concise personal assistant. Reply in plain text under 80 words. You cannot save items or set reminders. The user's saved data: " + String(context || "").slice(0, 4000) },
          { role: "user", content: question }
        ]
      })
    });
    if (!r.ok) {
      console.error("Groq error", r.status, await r.text());
      return res.status(502).json({ error: "AI service error" });
    }
    const data = await r.json();
    return res.status(200).json({ reply: data.choices[0].message.content });
  } catch (e) {
    console.error(e);
    return res.status(502).json({ error: "AI service unreachable" });
  }
};
