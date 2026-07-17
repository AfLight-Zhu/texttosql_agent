import {nextTick, ref} from "vue";
import {streamQuery} from "../api/query.js";

export function useChat(messagesEl) {
  const question = ref("");
  const loading = ref(false);
  const messages = ref([]);

  function scrollToBottom() {
    const el = messagesEl.value;
    if (!el) return;
    el.scrollTop = el.scrollHeight;
  }

  function handleStreamEvent(data, stepIndex) {
    const steps = messages.value[stepIndex].steps;

    if (data.type === "progress") {
      let step = steps.find((s) => s.text === data.step);

      if (!step) {
        step = {
          text: data.step,
          status: data.status,
        };
        steps.push(step);
      } else {
        step.status = data.status;
      }
    } else if (data.type === "result" && Array.isArray(data.data)) {
      messages.value.push({
        role: "assistant",
        type: "table",
        columns: Object.keys(data.data[0] || {}),
        rows: data.data,
        sql: data.sql || "",
      });
    } else if (data.type === "error") {
      messages.value.push({
        role: "assistant",
        type: "error",
        content: data.message || "发生错误",
      });
    }
  }

  async function sendQuestion() {
    if (!question.value || loading.value) return;

    const q = question.value;
    question.value = "";
    loading.value = true;

    messages.value.push({role: "user", type: "text", content: q});

    const stepIndex =
        messages.value.push({
          role: "assistant",
          type: "steps",
          steps: [],
        }) - 1;

    await nextTick();
    scrollToBottom();

    try {
      await streamQuery(q, async (data) => {
        handleStreamEvent(data, stepIndex);
        await nextTick();
        scrollToBottom();
      });
    } catch (e) {
      messages.value.push({
        role: "assistant",
        type: "error",
        content: e?.message || "请求失败",
      });
    } finally {
      loading.value = false;
      await nextTick();
      scrollToBottom();
    }
  }

  return {
    question,
    loading,
    messages,
    sendQuestion,
  };
}
