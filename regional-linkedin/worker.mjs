const ASIA = "https://www.linkedin.com/in/arvillagracia/";
const DEFAULT = "https://www.linkedin.com/in/reyvillagracia/";

export function destination(continent) {
  return continent === "AS" ? ASIA : DEFAULT;
}

export default {
  fetch(request) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }
    return new Response(null, {
      status: 302,
      headers: {
        Location: destination(request.cf?.continent),
        "Cache-Control": "private, no-store",
        "Referrer-Policy": "no-referrer"
      }
    });
  }
};
