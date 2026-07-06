export async function startBuild(prompt: string): Promise<{ session_id: string }> {
  const r = await fetch("/api/build", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ prompt }),
  });
  if (!r.ok) throw new Error(`build failed: ${r.status}`);
  return r.json();
}
