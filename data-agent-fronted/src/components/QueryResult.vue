<template>
  <div class="result-panel">
    <div class="result-toolbar">
      <div class="view-tabs">
        <button
            type="button"
            class="view-tab"
            :class="{ active: activeView === 'table' }"
            @click="activeView = 'table'"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
            <path d="M3 3h18v18H3zM3 9h18M3 15h18M9 3v18" stroke="currentColor" stroke-width="1.5"/>
          </svg>
          表格
        </button>
        <button
            type="button"
            class="view-tab"
            :class="{ active: activeView === 'chart' }"
            @click="switchToChart"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
            <path d="M18 20V10M12 20V4M6 20v-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          图表
        </button>
        <button
            v-if="sql"
            type="button"
            class="view-tab"
            :class="{ active: activeView === 'sql' }"
            @click="activeView = 'sql'"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
            <path d="M16 18l6-6-6-6M8 6l-6 6 6 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          SQL
        </button>
      </div>

      <div class="toolbar-right">
        <span class="result-count">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none">
            <path d="M4 6h16M4 12h16M4 18h10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
          {{ rows.length }} 行
        </span>
        <div class="export-actions">
          <button
              type="button"
              class="export-btn"
              :disabled="exporting || !rows.length"
              @click="handleExport('csv')"
          >
            {{ exporting ? "导出中..." : "CSV" }}
          </button>
          <button
              type="button"
              class="export-btn"
              :disabled="exporting || !rows.length"
              @click="handleExport('xlsx')"
          >
            Excel
          </button>
        </div>
      </div>
    </div>

    <div v-if="exportError" class="export-error">{{ exportError }}</div>

    <div v-if="activeView === 'table'" class="table-wrap">
      <table class="result-table">
        <thead>
        <tr>
          <th v-for="col in columns" :key="col">{{ col }}</th>
        </tr>
        </thead>
        <tbody>
        <tr v-for="(row, rIdx) in rows" :key="rIdx">
          <td v-for="col in columns" :key="col">{{ row[col] }}</td>
        </tr>
        </tbody>
      </table>
    </div>

    <div v-else-if="activeView === 'sql'" class="sql-wrap">
      <div class="sql-toolbar">
        <span class="sql-label">生成的 SQL</span>
        <button
            type="button"
            class="export-btn"
            @click="copySql"
        >
          {{ copied ? "已复制" : "复制" }}
        </button>
      </div>
      <pre class="sql-code"><code>{{ sql }}</code></pre>
    </div>

    <div v-else class="chart-wrap">
      <div v-if="inferring" class="chart-status">
        <div class="chart-loading">
          <span class="loading-ring"></span>
          <span>正在生成图表...</span>
        </div>
      </div>
      <div v-else-if="chartError" class="chart-error">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5"/>
          <path d="M12 8v4M12 16h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        {{ chartError }}
      </div>
      <div v-else-if="chartResult && !chartResult.chartable" class="chart-empty">
        <svg width="32" height="32" viewBox="0 0 48 48" fill="none" class="chart-empty-icon">
          <path d="M8 36l8-12 8 8 16-20" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="0.4"/>
          <circle cx="38" cy="12" r="4" fill="currentColor" opacity="0.15"/>
        </svg>
        <p>{{ chartResult.reason || "当前数据不适合生成图表" }}</p>
      </div>
      <ResultChart
          v-else-if="chartResult?.option"
          :option="chartResult.option"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";
import { useExport } from "../composables/useExport.js";
import { useChart } from "../composables/useChart.js";
import ResultChart from "./ResultChart.vue";

const props = defineProps({
  columns: {
    type: Array,
    required: true,
  },
  rows: {
    type: Array,
    required: true,
  },
  sql: {
    type: String,
    default: "",
  },
});

const activeView = ref("table");
const copied = ref(false);
const { exporting, exportError, exportQuery } = useExport();
const { inferring, chartError, chartResult, loadChart, resetChart } = useChart();

function handleExport(format) {
  exportQuery({
    columns: props.columns,
    rows: props.rows,
    format,
    filename: "query_result",
  });
}

function switchToChart() {
  activeView.value = "chart";
  if (!chartResult.value && !inferring.value) {
    loadChart({ columns: props.columns, rows: props.rows });
  }
}

async function copySql() {
  if (!props.sql) return;
  try {
    await navigator.clipboard.writeText(props.sql);
    copied.value = true;
    setTimeout(() => {
      copied.value = false;
    }, 2000);
  } catch {
    /* clipboard unavailable */
  }
}

watch(
  () => [props.columns, props.rows],
  () => {
    resetChart();
    if (activeView.value === "chart") {
      loadChart({ columns: props.columns, rows: props.rows });
    }
  }
);
</script>

<style scoped>
.result-panel {
  display: flex;
  flex-direction: column;
}

.result-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding: 12px 16px;
  border-bottom: 1px solid var(--color-border);
  background: var(--color-bg-subtle);
}

.view-tabs {
  display: flex;
  gap: 4px;
  padding: 3px;
  border-radius: var(--radius-full);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
}

.view-tab {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 14px;
  border: none;
  border-radius: var(--radius-full);
  background: transparent;
  color: var(--color-text-muted);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.view-tab:hover:not(.active) {
  color: var(--color-text-secondary);
  background: var(--color-bg-subtle);
}

.view-tab.active {
  background: var(--gradient-primary);
  color: #fff;
  box-shadow: 0 2px 8px rgba(79, 110, 247, 0.3);
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.result-count {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: var(--color-text-muted);
  font-weight: 500;
}

.export-actions {
  display: flex;
  gap: 6px;
}

.export-btn {
  padding: 5px 12px;
  border: 1px solid rgba(79, 110, 247, 0.2);
  border-radius: var(--radius-full);
  background: var(--color-primary-light);
  color: var(--color-primary);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.export-btn:hover:not(:disabled) {
  background: var(--color-primary);
  color: #fff;
  border-color: var(--color-primary);
}

.export-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.export-error,
.chart-error {
  display: flex;
  align-items: center;
  gap: 6px;
  margin: 10px 16px 0;
  padding: 8px 12px;
  border-radius: var(--radius-sm);
  background: var(--color-error-bg);
  color: var(--color-error);
  font-size: 12px;
}

.table-wrap {
  max-width: 100%;
  overflow-x: auto;
  padding: 0;
}

.result-table {
  width: max-content;
  min-width: 100%;
  table-layout: auto;
  border-collapse: collapse;
}

.result-table th,
.result-table td {
  padding: 10px 16px;
  white-space: nowrap;
  font-size: 13px;
  text-align: left;
  border-bottom: 1px solid var(--color-border);
}

.result-table th {
  background: var(--color-bg-subtle);
  font-weight: 600;
  color: var(--color-text-secondary);
  font-size: 12px;
  text-transform: none;
  letter-spacing: 0.01em;
  position: sticky;
  top: 0;
  z-index: 1;
}

.result-table tbody tr {
  transition: background var(--transition-fast);
}

.result-table tbody tr:hover {
  background: var(--color-primary-light);
}

.result-table tbody tr:last-child td {
  border-bottom: none;
}

.result-table td {
  color: var(--color-text-primary);
  font-variant-numeric: tabular-nums;
}

.chart-wrap {
  padding: 16px;
  min-height: 280px;
}

.chart-status {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 240px;
}

.chart-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: var(--color-text-muted);
  font-size: 13px;
}

.loading-ring {
  width: 32px;
  height: 32px;
  border: 3px solid var(--color-border);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.chart-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  min-height: 240px;
  color: var(--color-text-muted);
  text-align: center;
}

.chart-empty-icon {
  color: var(--color-text-muted);
  opacity: 0.6;
}

.chart-empty p {
  margin: 0;
  font-size: 13px;
}

.sql-wrap {
  padding: 16px;
}

.sql-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.sql-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-muted);
  letter-spacing: 0.02em;
}

.sql-code {
  margin: 0;
  padding: 14px 16px;
  border-radius: var(--radius-md);
  background: var(--color-bg-subtle);
  border: 1px solid var(--color-border);
  overflow-x: auto;
  font-family: "Cascadia Code", "Fira Code", Consolas, monospace;
  font-size: 13px;
  line-height: 1.6;
  color: var(--color-text-primary);
  white-space: pre-wrap;
  word-break: break-word;
}

.sql-code code {
  font-family: inherit;
}
</style>
