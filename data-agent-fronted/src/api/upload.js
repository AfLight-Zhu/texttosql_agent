const UPLOAD_URL = "/api/upload";

export async function uploadFile(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(UPLOAD_URL, {
    method: "POST",
    body: formData,
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || data.message || "上传失败");
  }
  return data;
}

export async function listUploadFiles() {
  const response = await fetch(UPLOAD_URL);
  if (!response.ok) {
    throw new Error("获取上传列表失败");
  }
  return response.json();
}
