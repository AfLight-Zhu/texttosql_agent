export async function inferChart({ columns, rows }) {

  const response = await fetch("/api/chart/infer", {

    method: "POST",

    headers: { "Content-Type": "application/json" },

    body: JSON.stringify({ columns, rows }),

  });



  if (!response.ok) {

    const data = await response.json().catch(() => ({}));

    throw new Error(data.detail || "图表推断失败");

  }



  return response.json();

}

