// Checks a login token against USER_TOKENS, e.g. "akash:TOKEN1,rahul:TOKEN2".
const crypto = require("crypto");
const hash = s => crypto.createHash("sha256").update(s).digest();

function users() {
  return String(process.env.USER_TOKENS || "").split(",").map(entry => {
    const i = entry.indexOf(":");
    return { name: entry.slice(0, i).trim(), token: entry.slice(i + 1).trim(), ok: i > 0 };
  }).filter(u => u.ok && u.name && u.token.length >= 12);
}

module.exports = {
  configured: () => users().length > 0,
  findUser(token) {
    if (typeof token !== "string") return null;
    const match = users().find(u => crypto.timingSafeEqual(hash(u.token), hash(token)));
    return match ? match.name : null;
  }
};
