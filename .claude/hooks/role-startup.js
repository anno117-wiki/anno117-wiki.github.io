#!/usr/bin/env node
// セッション名が並列の役名(家老・侍・忍者・隠密)のとき、prompts/startup-auto.md を読むよう促すフック。
// SessionStart と UserPromptSubmit の両方に登録する。
// - SessionStart: 起動・再開・/clear・圧縮の後は文脈に残らないので、毎回促す
// - UserPromptSubmit: 途中の /rename を拾う。同じ役では1回だけ促す

const fs = require('fs');
const os = require('os');
const path = require('path');

const ROLES = ['家老', '侍', '忍者', '隠密'];
const PROMPT_FILE = 'prompts/startup-auto.md';
const MARKER_DIR = path.join(os.tmpdir(), 'anno-role-startup');

function main(input) {
  const { hook_event_name: event, session_id: sessionId, session_title: title } = JSON.parse(input);
  if (!ROLES.includes(title)) return;

  // prompts/ は Git 管理外なので、無い環境(クラウドなど)では何もしない
  const root = process.env.CLAUDE_PROJECT_DIR || process.cwd();
  if (!fs.existsSync(path.join(root, PROMPT_FILE))) return;

  const marker = path.join(MARKER_DIR, String(sessionId).replace(/[^\w-]/g, '_'));
  if (event === 'UserPromptSubmit' && fs.existsSync(marker) && fs.readFileSync(marker, 'utf8') === title) return;
  fs.mkdirSync(MARKER_DIR, { recursive: true });
  fs.writeFileSync(marker, title);

  process.stdout.write(JSON.stringify({
    hookSpecificOutput: {
      hookEventName: event,
      additionalContext:
        `このセッションの名前は「${title}」で、並列セッションの役です。` +
        `${PROMPT_FILE} を読み、コードブロック内の手順に従ってください。`,
    },
  }));
}

let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => { input += chunk; });
process.stdin.on('end', () => {
  try {
    main(input);
  } catch (error) {
    // 失敗しても入力は止めない
    process.stderr.write(`role-startup: ${error.message}\n`);
  }
});
