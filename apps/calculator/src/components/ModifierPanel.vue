<template>
  <div class="modifier-panel">
    <h2 class="modifier-panel-title">{{ $t('ui.modifierSettings') }}</h2>

    <div class="settings-reset-row">
      <button
        id="reset-all-settings-btn"
        type="button"
        class="preset-delete-btn"
        @click="handleResetAll"
      >
        {{ $t('ui.resetAllSettings') }}
      </button>
      <span class="setting-description">{{ $t('ui.resetAllSettingsDesc') }}</span>
    </div>

    <div class="modifier-sections">
      <div
        v-for="modifier in modifiers"
        :key="modifier.id"
        class="modifier-section"
      >
        <div class="modifier-section-header">
          <h3>{{ $t(`modifiers.${modifier.id}`, modifier.label) }}</h3>
        </div>

        <div class="modifier-toggles">
          <button
            v-for="toggle in modifier.toggles"
            :key="toggle.key"
            :class="['modifier-toggle-btn', { active: isActive(toggle.key) }]"
            @click="handleToggle(toggle.key)"
          >
            <img
              v-if="toggle.icon"
              :src="`${iconsPath}${toggle.icon}`"
              :alt="toggle.label"
              class="toggle-icon"
            />
            <span class="toggle-label">{{ $t(`modifiers.${toggle.key}`, toggle.label) }}</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { I18nManager } from '@anno/shared';
import { ModifierRegistry } from '../ts/modules/ModifierRegistry';
import { SettingsManager } from '../ts/modules/SettingsManager';

interface ModifierToggle {
  key: string;
  label: string;
  icon?: string;
}

interface ModifierDefinition {
  id: string;
  label: string;
  toggles?: ModifierToggle[];
}

const i18n = I18nManager.getInstance();
const modifierRegistry = ModifierRegistry.getInstance();
const settingsManager = SettingsManager.getInstance();
const iconsPath = import.meta.env.BASE_URL + 'icons/';

const $t = (key: string, fallback?: string): string => {
  // 動的キー（アイテム等）は翻訳が無く fallback で表示するため、警告を出さずに分岐する
  if (fallback && !i18n.has(key)) {
    return fallback;
  }
  const result = i18n.t(key);
  const subKey = key.split('.').slice(1).join('.');
  if ((result === key || result === subKey) && fallback) {
    return fallback;
  }
  return result;
};

const modifiers = ref<ModifierDefinition[]>([]);
const activeToggles = ref<Set<string>>(new Set());

const loadModifiers = () => {
  try {
    modifiers.value = modifierRegistry.getDefinitions().filter((m) => !m.hidden);

    // アクティブな設定を読み込み
    const allToggles = modifiers.value.flatMap((m) => m.toggles ?? []);
    activeToggles.value = new Set(
      allToggles.filter((t) => settingsManager.getSetting(t.key)).map((t) => t.key)
    );
  } catch (error) {
    console.error('[ModifierPanel] Error loading modifiers:', error);
    modifiers.value = [];
    activeToggles.value = new Set();
  }
};

const isActive = (key: string): boolean => {
  return activeToggles.value.has(key);
};

const handleResetAll = () => {
  settingsManager.resetAll();
};

const handleToggle = (key: string) => {
  const currentValue = settingsManager.getSetting(key);
  settingsManager.setSetting(key, !currentValue);
  // setSetting() は内部で notify() を同期的に呼び、
  // settingsManager.onChange 経由の loadModifiers() が activeToggles を
  // 再構築するため、ここで重ねて操作すると二重トグルになり表示が反転する。
};

let unsubscribeRegistry: (() => void) | null = null;

onMounted(() => {
  loadModifiers();

  // SettingsManagerの変更を監視
  settingsManager.onChange(() => {
    loadModifiers();
  });

  // ModifierRegistryのDefinitions変更を監視（activeChainId変更対応）
  unsubscribeRegistry = modifierRegistry.onDefinitionsChanged(() => {
    loadModifiers();
  });
});

onUnmounted(() => {
  if (unsubscribeRegistry) {
    unsubscribeRegistry();
  }
});
</script>

<style scoped>
.modifier-panel {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  height: 100%;
  overflow-y: auto;
}

.modifier-panel-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--theme-color);
  margin: 0;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid var(--theme-color);
}

.modifier-sections {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.modifier-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.modifier-section-header h3 {
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.modifier-toggles {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.modifier-toggle-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem;
  border: 1px solid rgba(95, 3, 46, 0.2);
  border-radius: 8px;
  background: rgba(255, 233, 222, 0.1);
  cursor: pointer;
  transition: all 0.2s ease;
}

.modifier-toggle-btn:hover {
  background: rgba(255, 233, 222, 0.2);
  border-color: var(--theme-color);
}

.modifier-toggle-btn.active {
  background: var(--theme-color);
  border-color: var(--theme-color);
  color: var(--background);
}

.toggle-icon {
  width: 24px;
  height: 24px;
  object-fit: contain;
  flex-shrink: 0;
}

.toggle-label {
  font-size: 0.85rem;
  font-weight: 500;
  flex: 1;
  text-align: left;
}

@media (max-width: 768px) {
  /* .modifier-section にgridを当ててボタンを全幅整列 */
  .modifier-section {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
    gap: 0.5rem;
  }

  /* セクション名は全幅で表示 */
  .modifier-section-header {
    grid-column: 1 / -1;
  }

  /* .modifier-toggles を透過させてボタンをgridセルとして整列 */
  .modifier-toggles {
    display: contents;
  }

  .modifier-toggle-btn {
    width: 100%;
    height: auto;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 0.5rem 0.25rem;
  }

  .toggle-label {
    font-size: 0.7rem;
    text-align: center;
    line-height: 1.2;
    flex: none;
  }
}
</style>
