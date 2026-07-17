function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

function getFilenameFromDisposition(contentDisposition) {
  if (!contentDisposition) return null;
  const utf8Match = contentDisposition.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match) return decodeURIComponent(utf8Match[1]);
  const plainMatch = contentDisposition.match(/filename="?([^";\n]+)"?/i);
  return plainMatch ? plainMatch[1] : null;
}

export async function exportQueryResult({ columns, rows, format = "csv", filename }) {
  const response = await fetch("/api/export/query-result", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({columns, rows, format, filename}),
  });

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.detail || "导出失败");
  }

  const blob = await response.blob();
  const resolvedName =
      getFilenameFromDisposition(response.headers.get("Content-Disposition")) ||
      `query_result.${format}`;
  downloadBlob(blob, resolvedName);
}

export async function exportUploadFile(fileId, format = "csv") {
  const response = await fetch(`/api/export/upload/${fileId}?format=${format}`);

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.detail || "导出失败");
  }

  const blob = await response.blob();
  const resolvedName =
      getFilenameFromDisposition(response.headers.get("Content-Disposition")) ||
      `upload.${format}`;
  downloadBlob(blob, resolvedName);
}
