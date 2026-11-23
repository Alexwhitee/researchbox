const menu = document.querySelector('.menu');
const nav = document.querySelector('.nav');
const mobile = matchMedia('(max-width: 680px)');
function setMenu(open) {
  menu.hidden = !mobile.matches;
  nav.toggleAttribute('data-collapsible', mobile.matches);
  nav.hidden = mobile.matches && !open;
  menu.setAttribute('aria-expanded', String(mobile.matches && open));
}
setMenu(false);
mobile.addEventListener('change', () => setMenu(false));
menu.addEventListener('click', () => setMenu(nav.hidden));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && mobile.matches && !nav.hidden) {
    setMenu(false);
    menu.focus();
  }
});

const workflow = {
  contract: ['PAPER_CONTRACT.md', '先定义要验证的论断',
    'C1  检索器 R 在基准 W 上准确率更高\n对照：同一索引、同一评估预算\n证据：至少比较三个随机种子', '交给 experiment-plan 写实验卡。'],
  experiment: ['experiment_cards.json', '按实验卡执行并记录',
    'C1  R 与基线 B 使用同一批查询\n指标：Exact Match\n记录：配置、三个种子与原始输出', '结果文件先交给 result-audit 核对。'],
  ledger: ['claim-ledger.csv', '为每条结论记录证据',
    'C1  yes      基准 W 的准确率提高\nC2  partial  只测过部署环境 A\nC3  no       缺少第二数据集结果', '只把有账本条目且允许写入的结论交给写作。'],
  draft: ['links.csv', '把稿件句子对回账本',
    'C001 → C1  写明基准 W 的结果\nC002 → C2  只陈述环境 A 的延迟', 'check-links 比较句子判定和论断允许的上限。'],
};
const demoButtons = document.querySelectorAll('[data-step]');
const demoFields = ['demo-file', 'demo-heading', 'demo-example', 'demo-note'];
for (const button of demoButtons) {
  button.addEventListener('click', () => {
    for (const item of demoButtons) item.setAttribute('aria-pressed', String(item === button));
    workflow[button.dataset.step].forEach((value, index) => {
      document.getElementById(demoFields[index]).textContent = value;
    });
  });
}
for (const button of document.querySelectorAll('[data-copy]')) {
  button.hidden = false;
  button.addEventListener('click', async () => {
    const status = document.querySelector('.copy-status');
    try {
      await navigator.clipboard.writeText(document.getElementById(button.dataset.copy).textContent);
      status.textContent = '命令已复制';
    } catch {
      status.textContent = '请手动选择并复制命令';
    }
  });
}
const search = document.querySelector('#skill-search');
if (search) {
  search.closest('.filter').hidden = false;
  const groups = document.querySelectorAll('.skill-group');
  const count = document.querySelector('#skill-count');
  function filter() {
    const terms = search.value.toLowerCase().trim().split(/\s+/);
    let shown = 0;
    for (const group of groups) {
      let matches = 0;
      for (const row of group.querySelectorAll('tbody tr')) {
        row.hidden = !terms.every(term => row.textContent.toLowerCase().includes(term));
        matches += Number(!row.hidden);
      }
      group.hidden = matches === 0;
      shown += matches;
    }
    count.textContent = shown ? `显示 ${shown} 个技能` : '没有找到匹配的技能';
  }
  search.addEventListener('input', filter);
  filter();
}
