/**
 * 一覧ページの絞り込みで、結果が画面の外に出ないようにする（絞り込み欄は FilterBar）。
 *
 * 一覧を下までスクロールした状態で絞り込むと、一覧が縮んでページが短くなる。
 * スクロール位置は残るので、結果ではなくページ下部が画面に映ってしまう。
 * そこで、一覧の先頭が絞り込み欄より上に隠れているときだけ、先頭を絞り込み欄の直下へ戻す。
 * 一番上で入力するときは、先頭が見えているので動かさない。
 *
 * 絞り込み欄は画面の上に固定されている（position: sticky）が、一覧が短くなると、欄を置いた箱の下端に
 * 押し上げられて画面の外に出ることがある。そのため、今の欄の位置ではなく、固定されたときの位置
 * （CSS の top + 欄の高さ）を基準にする。
 *
 * @param barSelector 絞り込み欄（FilterBar）の CSS セレクタ
 * @param listSelector 一覧の先頭の要素の CSS セレクタ。PCの表とスマホのカードのように、
 *   片方が非表示になる組はカンマでつなぐ（表示されている最初の要素を測る）。
 */
export function keepListInView(barSelector: string, listSelector: string): void {
  const bar = document.querySelector<HTMLElement>(barSelector)
  if (!bar) return
  const stuckTop = parseFloat(getComputedStyle(bar).top)
  const barTop = Number.isFinite(stuckTop) ? stuckTop : bar.getBoundingClientRect().top
  const list = [...document.querySelectorAll<HTMLElement>(listSelector)].find((el) => el.offsetParent !== null)
  if (list) {
    const barBottom = barTop + bar.offsetHeight
    const listTop = list.getBoundingClientRect().top
    if (listTop < barBottom) window.scrollTo({ top: window.scrollY + listTop - barBottom - 8 })
    return
  }
  // 結果が0件で一覧の要素が無いときは、絞り込み欄を置いた箱の先頭まで戻す
  const boxTop = bar.parentElement?.getBoundingClientRect().top
  if (boxTop !== undefined && boxTop < barTop) window.scrollTo({ top: window.scrollY + boxTop - barTop })
}
