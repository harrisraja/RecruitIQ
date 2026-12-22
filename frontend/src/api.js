export async function api(path, data, method = "POST") {
  const options = { cache: "no-store" }
  const base = import.meta.env.DEV ? "http://127.0.0.1:8000" : ""
  if (data) {
    options.method = method
    if (data instanceof FormData) {
      options.body = data
    } else {
      options.headers = { "Content-Type": "application/json" }
      options.body = JSON.stringify(data)
    }
  }
  const res = await fetch(base + "/api" + path, options)
  if (!res.ok) {
    const error = await res.json().catch(() => ({}))
    const detail = error.detail
    const failure = new Error(Array.isArray(detail)
      ? detail[0].msg : detail || "Request failed")
    failure.status = res.status
    throw failure
  }
  return res.json()
}
