import { ref } from "vue";

import { inferChart } from "../api/chart.js";



export function useChart() {

  const inferring = ref(false);

  const chartError = ref("");

  const chartResult = ref(null);



  async function loadChart({ columns, rows }) {

    if (inferring.value || !rows?.length) return;



    inferring.value = true;

    chartError.value = "";

    chartResult.value = null;



    try {

      chartResult.value = await inferChart({ columns, rows });

    } catch (e) {

      chartError.value = e?.message || "图表加载失败";

    } finally {

      inferring.value = false;

    }

  }



  function resetChart() {

    chartResult.value = null;

    chartError.value = "";

  }



  return {

    inferring,

    chartError,

    chartResult,

    loadChart,

    resetChart,

  };

}

