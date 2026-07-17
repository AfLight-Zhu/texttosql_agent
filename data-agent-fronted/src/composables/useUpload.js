import {onMounted, ref} from "vue";
import {listUploadFiles, uploadFile} from "../api/upload.js";

export function useUpload(onUploadSuccess) {
  const uploads = ref([]);
  const uploading = ref(false);
  const uploadError = ref("");

  async function refreshUploads() {
    try {
      uploads.value = await listUploadFiles();
    } catch {
      uploads.value = [];
    }
  }

  async function handleFileSelect(event) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file || uploading.value) return;

    uploading.value = true;
    uploadError.value = "";

    try {
      const result = await uploadFile(file);
      await refreshUploads();
      onUploadSuccess?.(result);
    } catch (e) {
      uploadError.value = e?.message || "上传失败";
    } finally {
      uploading.value = false;
    }
  }

  onMounted(() => {
    refreshUploads();
  });

  return {
    uploads,
    uploading,
    uploadError,
    handleFileSelect,
    refreshUploads,
  };
}
