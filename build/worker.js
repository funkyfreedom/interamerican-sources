const HEAD = {
  "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "strict-origin-when-cross-origin"
};
async function contact(req, env) {
  const ct = req.headers.get("content-type") || "";
  let f;
  try { f = ct.includes("json") ? await req.json() : Object.fromEntries(await req.formData()); } catch { return new Response("Bad request", { status: 400 }); }
  if (f.website) return new Response("ok");
  const msg = String(f.message || "").trim();
  if (msg.length < 2 || msg.length > 10000) return new Response("Bad request", { status: 400 });
  const rec = { at: new Date().toISOString(), name: String(f.name || "").slice(0, 200), email: String(f.email || "").slice(0, 200), message: msg, page: req.headers.get("referer") || "", country: (req.cf && req.cf.country) || "" };
  await env.SITE.put(`inbox/${rec.at}-${crypto.randomUUID().slice(0, 8)}.json`, JSON.stringify(rec), { httpMetadata: { contentType: "application/json" } });
  return new Response("ok", { headers: HEAD });
}
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.hostname === "www.africamericas.org") { url.hostname = "africamericas.org"; return Response.redirect(url.toString(), 301); }
    if (url.pathname === "/api/contact") return req.method === "POST" ? contact(req, env) : new Response("Method not allowed", { status: 405 });
    if (req.method !== "GET" && req.method !== "HEAD") return new Response("Method not allowed", { status: 405 });
    let key = decodeURIComponent(url.pathname).replace(/^\/+/, "");
    if (key === "" || key.endsWith("/")) key += "index.html";
    if (key.includes("..")) return new Response("Bad request", { status: 400 });
    let obj = await env.SITE.get("site/" + key);
    if (!obj && !key.includes(".")) obj = await env.SITE.get("site/" + key + "/index.html");
    let status = 200;
    if (!obj) { obj = await env.SITE.get("site/404.html"); status = 404; }
    const h = new Headers(HEAD);
    obj.writeHttpMetadata(h);
    h.set("etag", obj.httpEtag);
    const long = /\.(png|jpg|ico|svg)$/.test(key) && status === 200;
    h.set("Cache-Control", status === 404 ? "no-store" : (long ? "public, max-age=2592000" : "public, max-age=300"));
    return new Response(req.method === "HEAD" ? null : obj.body, { status, headers: h });
  }
};
