<template>

  <div v-if="uploads.length || uploadError" class="upload-meta">

    <div v-if="uploads.length" class="upload-chips">

      <div v-for="item in uploads" :key="item.file_id" class="upload-chip" :title="item.table_name">

        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" class="chip-icon">

          <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" stroke="currentColor" stroke-width="1.5"/>

          <path d="M14 2v6h6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>

        </svg>

        <span class="chip-name">{{ item.original_name }}</span>

        <span class="chip-meta">{{ item.row_count }} 行</span>

      </div>

    </div>



    <div v-if="uploadError" class="upload-error">

      <svg width="13" height="13" viewBox="0 0 24 24" fill="none">

        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="1.5"/>

        <path d="M12 8v4M12 16h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>

      </svg>

      {{ uploadError }}

    </div>

  </div>

</template>



<script setup>

defineProps({

  uploads: {

    type: Array,

    default: () => [],

  },

  uploadError: {

    type: String,

    default: "",

  },

});

</script>



<style scoped>

.upload-meta {

  display: flex;

  flex-direction: column;

  gap: 6px;

}



.upload-chips {

  display: flex;

  flex-wrap: wrap;

  gap: 6px;

}



.upload-chip {

  display: inline-flex;

  align-items: center;

  gap: 5px;

  max-width: 100%;

  padding: 4px 10px 4px 8px;

  border-radius: var(--radius-full);

  background: var(--color-primary-light);

  border: 1px solid rgba(79, 110, 247, 0.15);

  font-size: 11px;

  color: var(--color-primary);

}



.chip-icon {

  flex-shrink: 0;

  opacity: 0.7;

}



.chip-name {

  font-weight: 500;

  white-space: nowrap;

  overflow: hidden;

  text-overflow: ellipsis;

  max-width: 220px;

}



.chip-meta {

  flex-shrink: 0;

  padding: 1px 6px;

  border-radius: var(--radius-full);

  background: rgba(79, 110, 247, 0.12);

  font-size: 10px;

  font-weight: 600;

}



.upload-error {

  display: flex;

  align-items: center;

  gap: 6px;

  padding: 6px 12px;

  border-radius: var(--radius-sm);

  background: var(--color-error-bg);

  color: var(--color-error);

  font-size: 12px;

}

</style>

