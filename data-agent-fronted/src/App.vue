<template>
  <div class="app-shell">
    <!-- 顶部导航 -->
    <header class="app-header">
      <div class="header-inner">
        <div class="brand">
          <div class="brand-icon">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
              <path d="M12 2L2 7l10 5 10-5-10-5z" fill="rgba(255,255,255,0.9)"/>
              <path d="M2 17l10 5 10-5M2 12l10 5 10-5" stroke="rgba(255,255,255,0.7)" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="brand-text">
            <span class="brand-name">智慧问数</span>
            <span class="brand-tag">AI 数据分析</span>
          </div>
        </div>
        <div class="header-status">
          <span class="status-dot"></span>
          <span class="status-text">在线</span>
        </div>
      </div>
    </header>

    <!-- 消息区 -->
    <main class="chat-main">
      <div ref="messagesEl" class="messages">
        <!-- 空状态 -->
        <div v-if="!messages.length && !loading" class="empty-state animate-fade-in">
          <div class="empty-icon">
            <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
              <rect x="4" y="8" width="40" height="32" rx="8" stroke="currentColor" stroke-width="1.5" opacity="0.3"/>
              <path d="M14 28l6-8 5 6 8-10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <circle cx="36" cy="16" r="4" fill="currentColor" opacity="0.2"/>
            </svg>
          </div>
          <h2 class="empty-title">开始你的数据探索</h2>
          <p class="empty-desc">用自然语言提问，AI 将自动理解并查询数据，支持表格展示与可视化图表</p>
          <div class="empty-suggestions">
            <button
                v-for="hint in suggestions"
                :key="hint"
                type="button"
                class="suggestion-chip"
                @click="question = hint"
            >
              {{ hint }}
            </button>
          </div>
        </div>

        <!-- 消息列表 -->
        <div
            v-for="(msg, index) in messages"
            :key="index"
            :class="['message-row', msg.role, 'animate-fade-in-up']"
            :style="{ animationDelay: `${Math.min(index * 0.05, 0.3)}s` }"
        >
          <div v-if="msg.role === 'assistant'" class="avatar avatar-assistant">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <rect x="3" y="4" width="18" height="14" rx="3" stroke="currentColor" stroke-width="1.5"/>
              <circle cx="9" cy="11" r="1.5" fill="currentColor"/>
              <circle cx="15" cy="11" r="1.5" fill="currentColor"/>
              <path d="M9 15h6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
              <path d="M12 18v2M8 20h8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
          </div>

          <div :class="['bubble', msg.type === 'error' ? 'bubble-error' : '', msg.type === 'table' ? 'bubble-table' : '']">
            <!-- 文本 -->
            <div v-if="msg.type === 'text'" class="bubble-text">
              {{ msg.content }}
            </div>

            <!-- 进度步骤 -->
            <div v-else-if="msg.type === 'steps'" class="steps">
              <div class="steps-header">
                <span class="steps-label">执行进度</span>
              </div>
              <div v-for="(step, sIdx) in msg.steps" :key="sIdx" class="step">
                <span class="dot" :class="step.status">
                  <span v-if="step.status === 'running'" class="dot-pulse"></span>
                </span>
                <span class="step-text">{{ step.text }}</span>
              </div>
            </div>

            <!-- 查询结果 -->
            <QueryResult
                v-else-if="msg.type === 'table'"
                :columns="msg.columns"
                :rows="msg.rows"
                :sql="msg.sql"
            />

            <!-- 错误 -->
            <div v-else-if="msg.type === 'error'" class="error-content">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" class="error-icon">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5"/>
                <path d="M12 8v4M12 16h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
              <span>{{ msg.content }}</span>
            </div>
          </div>

          <div v-if="msg.role === 'user'" class="avatar avatar-user">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="1.5"/>
              <path d="M4 20c0-4 3.6-7 8-7s8 3 8 7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
          </div>
        </div>

        <!-- Loading 指示器 -->
        <div v-if="loading" class="message-row assistant loading-row animate-fade-in">
          <div class="avatar avatar-assistant">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <rect x="3" y="4" width="18" height="14" rx="3" stroke="currentColor" stroke-width="1.5"/>
              <circle cx="9" cy="11" r="1.5" fill="currentColor"/>
              <circle cx="15" cy="11" r="1.5" fill="currentColor"/>
            </svg>
          </div>
          <div class="bubble bubble-loading">
            <div class="typing-indicator">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>

        <div class="messages-bottom-spacer"></div>
      </div>
    </main>

    <!-- 底部输入区 -->
    <footer class="composer-dock">
      <div class="composer-inner">
        <FileUpload
            :uploads="uploads"
            :upload-error="uploadError"
        />
        <div class="input-box">
          <label
              class="upload-inline"
              :class="{ disabled: uploading }"
              title="上传 Excel / CSV"
          >
            <svg v-if="!uploading" width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span v-else class="send-spinner"></span>
            <input
                type="file"
                accept=".csv,.xlsx,.xls"
                :disabled="uploading"
                @change="handleFileSelect"
            />
          </label>
          <div class="input-divider"></div>
          <input
              v-model="question"
              @keyup.enter="sendQuestion"
              placeholder="输入你的问题，例如：各地区的销售额是多少？"
          />
          <button
              class="send-btn"
              @click="sendQuestion"
              :disabled="loading || !question.trim()"
          >
            <svg v-if="!loading" width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span v-else class="send-spinner"></span>
          </button>
        </div>
        <p class="composer-hint">智慧问数可能会产生不准确的信息，请核实重要数据</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import {ref} from "vue";
import FileUpload from "./components/FileUpload.vue";
import QueryResult from "./components/QueryResult.vue";
import {useChat} from "./composables/useChat.js";
import {useUpload} from "./composables/useUpload.js";

const messagesEl = ref(null);
const {question, loading, messages, sendQuestion} = useChat(messagesEl);

const suggestions = [
  "查询各地区的销售总额",
  "统计每月订单数量",
  "哪个产品销量最高？",
];

function handleUploadSuccess(result) {
  messages.value.push({
    role: "assistant",
    type: "text",
    content: `文件「${result.original_name}」上传成功，共 ${result.row_count} 行 ${result.column_count} 列，已导入表 ${result.table_name}，可以直接提问。`,
  });
}

const {uploads, uploading, uploadError, handleFileSelect} = useUpload(handleUploadSuccess);
</script>

<style scoped>
.app-shell {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

/* ── Header ── */
.app-header {
  flex-shrink: 0;
  height: var(--header-height);
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(16px) saturate(180%);
  border-bottom: 1px solid var(--color-border);
  z-index: 100;
}

.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  height: 100%;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-icon {
  width: 38px;
  height: 38px;
  border-radius: var(--radius-md);
  background: var(--gradient-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(79, 110, 247, 0.35);
}

.brand-text {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.brand-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--color-text-primary);
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.brand-tag {
  font-size: 11px;
  color: var(--color-text-muted);
  font-weight: 500;
}

.header-status {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: var(--radius-full);
  background: var(--color-success-bg);
  font-size: 12px;
  color: var(--color-success);
  font-weight: 500;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-success);
  animation: pulse 2s ease-in-out infinite;
}

/* ── Chat Main ── */
.chat-main {
  flex: 1;
  overflow: hidden;
  position: relative;
}

.messages {
  height: 100%;
  overflow-y: auto;
  padding: 32px 24px 24px;
  max-width: var(--chat-max-width);
  margin: 0 auto;
}

/* ── Empty State ── */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  padding: 64px 24px 32px;
}

.empty-icon {
  width: 80px;
  height: 80px;
  border-radius: var(--radius-xl);
  background: var(--color-primary-light);
  color: var(--color-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 24px;
}

.empty-title {
  margin: 0 0 8px;
  font-size: 22px;
  font-weight: 700;
  color: var(--color-text-primary);
  letter-spacing: -0.03em;
}

.empty-desc {
  margin: 0 0 28px;
  font-size: 14px;
  color: var(--color-text-secondary);
  max-width: 420px;
  line-height: 1.7;
}

.empty-suggestions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  max-width: 520px;
}

.suggestion-chip {
  padding: 8px 16px;
  border-radius: var(--radius-full);
  border: 1px solid var(--color-border-strong);
  background: var(--color-surface);
  color: var(--color-text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-xs);
}

.suggestion-chip:hover {
  border-color: var(--color-primary);
  color: var(--color-primary);
  background: var(--color-primary-light);
  box-shadow: var(--shadow-sm);
  transform: translateY(-1px);
}

/* ── Messages ── */
.message-row {
  display: flex;
  margin-bottom: 20px;
  gap: 12px;
}

.message-row.assistant {
  justify-content: flex-start;
}

.message-row.user {
  justify-content: flex-end;
}

.avatar {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: 2px;
}

.avatar-assistant {
  background: var(--color-primary-light);
  color: var(--color-primary);
  border: 1px solid rgba(79, 110, 247, 0.15);
}

.avatar-user {
  background: var(--color-bg-subtle);
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border);
}

.bubble {
  max-width: min(780px, 78%);
  padding: 14px 18px;
  border-radius: var(--radius-lg);
  font-size: 14px;
  line-height: 1.65;
  transition: box-shadow var(--transition-fast);
}

.message-row.assistant .bubble {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-xs);
  border-top-left-radius: 4px;
}

.message-row.user .bubble {
  background: var(--gradient-primary);
  color: var(--color-text-inverse);
  box-shadow: 0 4px 16px rgba(79, 110, 247, 0.3);
  border-top-right-radius: 4px;
}

.bubble-table {
  padding: 0;
  overflow: hidden;
  background: var(--color-surface) !important;
  border: 1px solid var(--color-border) !important;
  box-shadow: var(--shadow-sm) !important;
  max-width: min(820px, 92%);
}

.bubble-error {
  background: var(--color-error-bg) !important;
  border: 1px solid rgba(239, 68, 68, 0.2) !important;
  color: var(--color-error) !important;
}

.bubble-text {
  white-space: pre-wrap;
  word-break: break-word;
}

/* ── Steps ── */
.steps {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 220px;
}

.steps-header {
  padding-bottom: 8px;
  border-bottom: 1px solid var(--color-border);
  margin-bottom: 2px;
}

.steps-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.step {
  display: flex;
  align-items: center;
  gap: 10px;
}

.step-text {
  font-size: 13px;
  color: var(--color-text-secondary);
}

.dot {
  position: relative;
  flex-shrink: 0;
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.dot.running {
  background: var(--color-warning);
}

.dot.success {
  background: var(--color-success);
}

.dot.error {
  background: var(--color-error);
}

.dot-pulse {
  position: absolute;
  inset: -3px;
  border-radius: 50%;
  border: 2px solid var(--color-warning);
  animation: pulse 1.2s ease-in-out infinite;
}

/* ── Error ── */
.error-content {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-weight: 500;
}

.error-icon {
  flex-shrink: 0;
  margin-top: 2px;
}

/* ── Loading ── */
.bubble-loading {
  padding: 16px 20px;
}

.typing-indicator {
  display: flex;
  gap: 5px;
  align-items: center;
}

.typing-indicator span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-text-muted);
  animation: dotBounce 1.4s ease-in-out infinite;
}

.typing-indicator span:nth-child(2) { animation-delay: 0.16s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.32s; }

/* ── Composer ── */
.composer-dock {
  flex-shrink: 0;
  padding: 0 16px 20px;
  background: linear-gradient(to top, var(--color-bg) 60%, transparent);
}

.composer-inner {
  max-width: var(--composer-max-width);
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-box {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 6px 6px 8px;
  border-radius: var(--radius-xl);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid var(--color-border-strong);
  box-shadow: var(--shadow-glow);
  transition: box-shadow var(--transition-fast), border-color var(--transition-fast);
}

.input-box:focus-within {
  border-color: rgba(79, 110, 247, 0.4);
  box-shadow: var(--shadow-glow), 0 0 0 3px rgba(79, 110, 247, 0.08);
}

.upload-inline {
  position: relative;
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--color-text-muted);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.upload-inline:hover:not(.disabled) {
  color: var(--color-primary);
  background: var(--color-primary-light);
}

.upload-inline.disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.upload-inline input {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
}

.input-divider {
  flex-shrink: 0;
  width: 1px;
  height: 22px;
  background: var(--color-border);
}

.input-box input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 15px;
  color: var(--color-text-primary);
  font-family: var(--font-sans);
  line-height: 1.5;
  min-width: 0;
}

.input-box input::placeholder {
  color: var(--color-text-muted);
}

.send-btn {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  border: none;
  background: var(--gradient-primary);
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  box-shadow: 0 4px 12px rgba(79, 110, 247, 0.35);
}

.send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 6px 20px rgba(79, 110, 247, 0.45);
}

.send-btn:active:not(:disabled) {
  transform: scale(0.97);
}

.send-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.send-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

.composer-hint {
  margin: 0;
  text-align: center;
  font-size: 11px;
  color: var(--color-text-muted);
}

.messages-bottom-spacer {
  height: 16px;
}

/* ── Responsive ── */
@media (max-width: 768px) {
  .header-inner {
    padding: 0 16px;
  }

  .brand-tag {
    display: none;
  }

  .messages {
    padding: 20px 16px 16px;
  }

  .bubble {
    max-width: 88%;
  }

  .bubble-table {
    max-width: 95%;
  }

  .empty-state {
    padding: 40px 16px 24px;
  }

  .empty-title {
    font-size: 18px;
  }

  .suggestion-chip {
    font-size: 12px;
    padding: 7px 12px;
  }

  .composer-dock {
    padding: 0 12px 16px;
  }
}

@media (max-width: 480px) {
  .header-status {
    display: none;
  }

  .input-box input {
    font-size: 14px;
  }
}
</style>
