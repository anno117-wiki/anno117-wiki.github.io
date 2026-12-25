// スキルツリーのブランチごとの色。一覧ページの左の帯と、ツリーの接続線に使う。
// SVG の属性(stroke)にも入れるので、CSS の変数ではなく色の値で持つ。
export const BRANCH_COLORS: Record<string, string> = {
  economy: '#16a34a',
  civic: '#7c3aed',
  military: '#dc2626',
  dlc01: '#d97706',
  dlc02: '#0891b2',
  dlc03: '#059669',
}

/** 色を決めていないブランチ(今後の DLC など)の色 */
export const BRANCH_COLOR_FALLBACK = '#888'
