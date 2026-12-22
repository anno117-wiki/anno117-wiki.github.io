// 祭りの名前の後ろに付ける祭神の名前（短縮形）。表示のときだけ付け、データの名前は変えない。
// 出どころ: 祭りの正式名（「マルスの祭り」など）と、アイギュプトの祭りの内部名（Festival Sobek / Isis / Thoth、DLC03）。
// 付けないもの: 「歓喜の祭り」のように神の名前でなくテーマで呼ばれる祭りと、エプルム・ヨウィ祭（ユピテルは実機で見かけないため）。
const FESTIVAL_GODS: Record<string, string> = {
  'アルミルストリウム祭': 'マルス',
  'ケレアリア祭': 'ケレース',
  'ネプトゥーナリア祭': 'ネプトゥーヌス',
  // 正式名は「メルクリウス・ルグス」。後半だけに縮める
  'ルグナサード祭': 'ルグス',
  'エポナリア祭': 'エポナ',
  'ケルヌンナリア祭': 'ケルヌンノス',
  'クインクアトリア祭': 'ミネルヴァ',
  'ウルカナリア祭': 'ウルカヌス',
  '放蕩の祭り「スウコス祭」': 'セベク',
  // 正式名は「イシス・バステト」。前半だけに縮める
  '純潔の祭り「バステイア祭」': 'イシス',
  '魔術の祭り「トリスメギスティオン」': 'トト',
}

/** 祭りの名前に祭神を付ける（例: ケルヌンナリア祭 -> ケルヌンナリア祭（ケルヌンノス））。対応が無ければそのまま返す */
export function withFestivalGod(name: string): string {
  const god = FESTIVAL_GODS[name]
  return god ? `${name}（${god}）` : name
}

/** 文の中に出てくる祭りの名前すべてに祭神を付ける（例: 「ケレアリア祭の報酬（0.1%）」） */
export function withFestivalGodInText(text: string): string {
  let result = text
  for (const name of Object.keys(FESTIVAL_GODS)) {
    result = result.split(name).join(withFestivalGod(name))
  }
  return result
}
