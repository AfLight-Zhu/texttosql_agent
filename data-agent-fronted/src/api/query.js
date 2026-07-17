const API_URL = "/api/query";

export async function streamQuery(query, onEvent) {
  const response = await fetch(API_URL, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({query}),
  });

  if (!response.ok) {
    const errorText = await response.text().catch(() => "");
    throw new Error(errorText || `请求失败 (${response.status})`);
  }

  if (!response.body) throw new Error("服务器未返回流");

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const {value, done} = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, {stream: true});
    const events = buffer.split("\n\n");
    buffer = events.pop();

    for (const evt of events) {
      const line = evt.trim();
      if (!line.startsWith("data:")) continue;

      let data;
      try {
        data = JSON.parse(line.replace(/^data:\s*/, ""));
      } catch {
        continue;
      }

      await onEvent(data);
    }
  }
}
