export async function api(path, data) {
  const response = await fetch(path, data === undefined ? undefined : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data),
  });
  if (response.ok) return response.json();
  let message = response.statusText;
  try {
    const result = await response.json();
    message = result?.error || message;
  } catch {
    // Error responses can have a non-JSON body.
  }
  throw new Error(message || String(response.status));
}
