<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from "vue";
import * as echarts from "echarts";

const props = defineProps({
  option: {
    type: Object,
    required: true,
  },
});

const chartRef = ref(null);
let chartInstance = null;

function applyTheme(option) {
  return {
    backgroundColor: "transparent",
    textStyle: {
      fontFamily: '"Inter", "PingFang SC", "Microsoft YaHei", sans-serif',
      color: "#475569",
    },
    ...option,
    grid: {
      left: "3%",
      right: "4%",
      bottom: "3%",
      top: option.legend ? "15%" : "8%",
      containLabel: true,
      ...(option.grid || {}),
    },
    tooltip: {
      backgroundColor: "rgba(255, 255, 255, 0.96)",
      borderColor: "rgba(15, 23, 42, 0.08)",
      borderWidth: 1,
      textStyle: { color: "#0f172a", fontSize: 13 },
      extraCssText: "box-shadow: 0 4px 20px rgba(15,23,42,0.1); border-radius: 8px;",
      ...(option.tooltip || {}),
    },
    xAxis: Array.isArray(option.xAxis)
      ? option.xAxis
      : {
          axisLine: { lineStyle: { color: "rgba(15,23,42,0.1)" } },
          axisTick: { show: false },
          axisLabel: { color: "#64748b", fontSize: 12 },
          ...(option.xAxis || {}),
        },
    yAxis: Array.isArray(option.yAxis)
      ? option.yAxis
      : {
          axisLine: { show: false },
          axisTick: { show: false },
          splitLine: { lineStyle: { color: "rgba(15,23,42,0.06)", type: "dashed" } },
          axisLabel: { color: "#64748b", fontSize: 12 },
          ...(option.yAxis || {}),
        },
    color: option.color || ["#4f6ef7", "#7c3aed", "#10b981", "#f59e0b", "#ef4444"],
    series: (option.series || []).map((s) => ({
      ...s,
      itemStyle: {
        borderRadius: s.type === "bar" ? [4, 4, 0, 0] : 0,
        ...(s.itemStyle || {}),
      },
      emphasis: {
        focus: "series",
        ...(s.emphasis || {}),
      },
    })),
  };
}

function renderChart() {
  if (!chartRef.value || !props.option) return;
  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value, null, { renderer: "canvas" });
  }
  chartInstance.setOption(applyTheme(props.option), true);
}

function handleResize() {
  chartInstance?.resize();
}

onMounted(() => {
  renderChart();
  window.addEventListener("resize", handleResize);
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", handleResize);
  chartInstance?.dispose();
  chartInstance = null;
});

watch(
  () => props.option,
  () => {
    renderChart();
  },
  { deep: true }
);
</script>

<style scoped>
.chart-container {
  width: 100%;
  min-height: 300px;
  border-radius: var(--radius-md);
}
</style>
