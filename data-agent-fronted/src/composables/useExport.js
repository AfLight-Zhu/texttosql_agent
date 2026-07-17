import {ref} from "vue";
import {exportQueryResult, exportUploadFile} from "../api/export.js";

export function useExport() {
  const exporting = ref(false);
  const exportingFileId = ref("");
  const exportError = ref("");

  async function exportQuery({columns, rows, format = "csv", filename = "query_result"}) {
    if (exporting.value || !rows?.length) return;

    exporting.value = true;
    exportError.value = "";

    try {
      await exportQueryResult({columns, rows, format, filename});
    } catch (e) {
      exportError.value = e?.message || "导出失败";
    } finally {
      exporting.value = false;
    }
  }

  async function exportUpload(fileId, format = "csv") {
    if (exportingFileId.value) return;

    exportingFileId.value = fileId;
    exportError.value = "";

    try {
      await exportUploadFile(fileId, format);
    } catch (e) {
      exportError.value = e?.message || "导出失败";
    } finally {
      exportingFileId.value = "";
    }
  }

  return {
    exporting,
    exportingFileId,
    exportError,
    exportQuery,
    exportUpload,
  };
}
