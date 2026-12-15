export function recent(source) {
  const section = source.split(/^## Done \(milestones\)\s*$/m)[1]?.split(/^## /m)[0];
  if (!section) return [];
  const rows = [];
  for (const line of section.split(/\r?\n/)) {
    const match = /^\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|$/.exec(line.trim());
    if (!match || match[1] === 'Commit' || /^:?-+:?$/.test(match[1])) continue;
    rows.push({ title: match[2], id: line.match(/\bT\d+\b/)?.[0] ?? null });
    if (rows.length === 5) break;
  }
  return rows;
}

export function nextUp(tasks) {
  const order = ['review', 'changes', 'in-progress', 'todo'];
  const done = new Set(tasks.filter(task => task.status === 'done').map(task => task.id));
  return tasks.filter(task => task.implementer === 'codex' && task.category !== 'Todo by user' &&
    !task.error && order.includes(task.status) &&
    (task.status !== 'todo' || task.depends_on.every(id => done.has(id))))
    .sort((a,b) => order.indexOf(a.status) - order.indexOf(b.status) ||
      a.id.localeCompare(b.id, 'en', { numeric: true })).slice(0,5);
}

export async function homeBoard(rows, readTask) {
  const board = await Promise.all(rows.map(async task => {
    if (task.status !== 'review' || task.category !== 'Todo by user') return task;
    const detail = await readTask(task.id);
    if (!detail?.frontMatter.needs_owner_approval || detail.frontMatter.waiting_on === 'owner') return task;
    const review = detail.body.split(/^## Review\s*$/m).at(-1);
    const verdicts = [...review.matchAll(/^VERDICT:\s*(approve|request changes)\s*$/gmi)];
    if (verdicts.at(-1)?.[1].toLowerCase() === 'approve') return task;
    return { ...task, category: 'Working', owner_action: '' };
  }));
  return { next: nextUp(board), owner: board.filter(task => task.category === 'Todo by user') };
}
