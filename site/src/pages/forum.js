import { esc, forum, demoNotice, PH, site } from '../lib.js'

function iconRow() {
  const links = [
    ['#/gallery', 'thumbhome.gif', '相册首页'],
    ['#/forum', 'home.gif', '论坛首页'],
    ['#/forum', 'help.gif', '帮助'],
    ['#/search', 'search.gif', '搜索'],
    ['#/login', 'login.gif', '登录'],
    ['#/register', 'register.gif', '注册'],
  ]
  return links
    .map(
      ([href, icon, label]) =>
        `<a href="${href}" title="${esc(label)}"><img src="assets/forum/icons/${icon}" alt="${esc(
          label
        )}" /></a>`
    )
    .join('')
}

export function forumShell({ content, title = 'THUMB队友论坛' }) {
  return `
  <div class="forum-root">
    <div class="forum-page">
      <header class="forum-header">
        <a class="forum-logo" href="#/forum"><img src="${PH.smflogo}" alt="THUMB 论坛 logo（原图未存档，占位）" /></a>
        <div class="forum-icons">${iconRow()}</div>
      </header>
      <div class="forum-topbar">
        <span class="forum-time">十一月 29, 2006, 06:13:04 pm</span>
        <span>欢迎光临, 访客 . 请先 <a href="#/login">登入</a> 或 <a href="#/register">注册一个账号</a> .</span>
      </div>
      <div class="forum-announce">公告: ${esc(forum.announcements[1])}</div>
      ${content}
      <div class="forum-footer">
        <div>${esc(title)} &nbsp;|&nbsp; <a href="#/forum/stats">统计资料中心</a> &nbsp;|&nbsp;
          <a href="#/forum/recent">最新文章</a></div>
        <div>THUMB队友论坛© 2004, smf.cn &amp; fmben.com&nbsp;. 版权所有.</div>
        <div>Powered by SMF 1.0.3 Lewis Media .</div>
        <div class="replica-note-line"><a href="#/about">本站为 2006 年存档的纯前端复刻 · 复刻说明</a></div>
      </div>
    </div>
  </div>`
}

function boardRows(category) {
  const rows = category.boards
    .map((b) => {
      const last = b.lastTopic
        ? `${esc(b.lastTopic)}<br /><span class="muted">${esc(b.lastAuthor || '')} ${
            b.lastDate ? '· ' + esc(b.lastDate) : ''
          }</span>`
        : '<span class="muted">N/A</span>'
      return `
      <tr>
        <td class="f-icon"><img src="assets/forum/icons/off.gif" alt="" width="19" height="18" /></td>
        <td class="f-main">
          <b><a href="#/forum/board/${esc(b.id)}">${esc(b.name)}</a></b><br />
          <span class="muted">${esc(b.desc || '')}</span>
        </td>
        <td class="f-num">${b.topics ?? 0}</td>
        <td class="f-num">${b.posts ?? 0}</td>
        <td class="f-last">${last}</td>
      </tr>`
    })
    .join('')
  return `
    <tr><td colspan="5" class="f-cat">${esc(category.name)}</td></tr>
    ${rows}`
}

export function forumIndexPage() {
  const boards = forum.categories.map(boardRows).join('')
  const s = forum.stats
  const content = `
    <table class="forum-table">
      <tr class="f-head">
        <td colspan="2">版面名称</td><td class="f-num">主题</td>
        <td class="f-num">文章</td><td class="f-last">最后发表</td>
      </tr>
      ${boards}
    </table>

    <div class="forum-info">
      <div class="f-cat">THUMB队友论坛 - 信息中心</div>
      <div class="info-grid">
        <div>
          <h3>论坛统计资料</h3>
          <p>总主题数：<b>${s.topics}</b>　总文章数：<b>${s.posts}</b>　总会员数：<b>${s.members}</b><br />
             最新注册会员：<b>${esc(s.latestMember)}</b>　在线会员：<b>${s.online}</b><br />
             最高在线人数：${esc(s.maxOnline)}　男女比率：${esc(s.genderRatio)}<br />
             平均每日注册：${s.avgRegDay} 人　平均每日文章：${s.avgPostsDay} 篇</p>
          <p><a href="#/forum/stats">[ 详细统计资料 ]</a>　<a href="#/forum/recent">[ 查看最近发表的文章 ]</a></p>
        </div>
        <div>
          <h3>发帖前十名</h3>
          <ol class="top-posters">
            ${s.topPosters.map(([n, c]) => `<li>${esc(n)} <span class="muted">${c} 帖</span></li>`).join('')}
          </ol>
        </div>
      </div>
    </div>`
  return { title: 'THUMB队友论坛 - 论坛首页', html: forumShell({ content }) }
}

export function forumBoardPage(id) {
  const board = forum.boards[id]
  if (!board) return forumIndexPage()
  const cat = forum.categories.find((c) => c.boards.some((b) => b.id === id))
  const rows = board.topics
    .map(
      (t) => `
      <tr>
        <td class="f-icon"><img src="assets/forum/icons/off.gif" alt="" width="19" height="18" /></td>
        <td class="f-main"><a href="#/forum/topic/${esc(t.id)}">${esc(t.subject)}</a></td>
        <td class="f-author">${esc(t.author || '-')}</td>
        <td class="f-num">${t.replies ?? 0}</td>
        <td class="f-num">${t.views ?? 0}</td>
        <td class="f-last">${esc(t.last || '')}</td>
      </tr>`
    )
    .join('')
  const body = board.topics.length
    ? `<table class="forum-table">
        <tr class="f-head"><td colspan="2">主题</td><td>作者</td>
          <td class="f-num">回复</td><td class="f-num">查看</td><td class="f-last">最后发表</td></tr>
        ${rows}
      </table>`
    : `<div class="forum-empty">本版面页面未存档（80-89 级 老树皮），仅保留版面信息。</div>`
  const content = `
    <div class="forum-crumb">
      <a href="#/forum">THUMB队友论坛</a> › ${esc(cat ? cat.name : '')} › ${esc(board.name)}
    </div>
    <div class="forum-banner">${esc(board.name)}${board.desc ? ' — ' + esc(board.desc) : ''}</div>
    ${body}
    <div class="forum-links"><a href="#/forum">« 返回论坛首页</a></div>`
  return { title: `${board.name} - THUMB队友论坛`, html: forumShell({ content }) }
}

export function forumTopicPage(id) {
  const t = forum.topics[id]
  if (!t) {
    const board = forum.categories.flatMap((c) => c.boards).find((b) => b.id === '1')
    const content = `
      <div class="forum-crumb"><a href="#/forum">THUMB队友论坛</a> › 主题 #${esc(id)}</div>
      <div class="forum-empty">
        <p><b>该主题的正文页面未存档。</b></p>
        <p>Wayback 只保留了主题标题，没有保留帖子内容。按复刻约定，此页用占位提示。</p>
        <p>你可以在 <a href="#/forum/board/1">本站站务</a>、<a href="#/forum/board/2">军乐特快</a> 等版面看到所有已存档的主题标题。</p>
      </div>`
    return { title: `主题 #${id} - THUMB队友论坛`, html: forumShell({ content }) }
  }
  const board = forum.boards[t.board]
  const posts = t.posts
    .map(
      (p, i) => `
      <div class="post">
        <div class="post-author">
          <b>${esc(p.author)}</b><br />
          <span class="muted">${esc(p.rank || '')}<br />文章: ${p.count ?? '-'}</span>
          ${p.sig ? `<div class="post-sig">${esc(p.sig)}</div>` : ''}
        </div>
        <div class="post-body">
          <div class="post-head">${esc(p.title)} <span class="muted">${esc(p.date)}</span></div>
          ${p.paras.map((x) => `<p>${esc(x)}</p>`).join('')}
        </div>
      </div>`
    )
    .join('')
  const content = `
    <div class="forum-crumb">
      <a href="#/forum">THUMB队友论坛</a> ›
      <a href="#/forum/board/${esc(t.board)}">${esc(board ? board.name : '版面')}</a> ›
      ${esc(t.subject)}
    </div>
    <div class="forum-banner">主题: ${esc(t.subject)} &nbsp;(阅读 ${t.views} 次)</div>
    <div class="posts">${posts}</div>
    <div class="forum-links">« <a href="#/forum/board/${esc(t.board)}">返回版面</a>　
      <a href="#/forum">返回论坛首页</a></div>`
  return { title: `${t.subject} - THUMB队友论坛`, html: forumShell({ content }) }
}

export function forumStatsPage() {
  const s = forum.stats
  const content = `
    <div class="forum-crumb"><a href="#/forum">THUMB队友论坛</a> › 统计资料中心</div>
    <div class="forum-banner">THUMB队友论坛 - 统计资料中心</div>
    <table class="forum-table stats-table">
      <tr><td>总会员人数</td><td class="f-num">${s.members}</td></tr>
      <tr><td>总文章数</td><td class="f-num">${s.posts}</td></tr>
      <tr><td>总主题数</td><td class="f-num">${s.topics}</td></tr>
      <tr><td>总分类数量</td><td class="f-num">${s.categories}</td></tr>
      <tr><td>版面总计</td><td class="f-num">${s.boards}</td></tr>
      <tr><td>在线人数</td><td class="f-num">${s.online}</td></tr>
      <tr><td>最高在线人数</td><td>${esc(s.maxOnline)}</td></tr>
      <tr><td>平均每日注册人数</td><td class="f-num">${s.avgRegDay}</td></tr>
      <tr><td>平均每日文章数</td><td class="f-num">${s.avgPostsDay}</td></tr>
      <tr><td>平均每日主题数</td><td class="f-num">${s.avgTopicsDay}</td></tr>
      <tr><td>男女比率</td><td>${esc(s.genderRatio)}</td></tr>
      <tr><td>最新注册会员</td><td>${esc(s.latestMember)}</td></tr>
    </table>
    <h3>发表者前十名</h3>
    <ol class="top-posters">
      ${s.topPosters.map(([n, c]) => `<li>${esc(n)} <span class="muted">${c}</span></li>`).join('')}
    </ol>`
  return { title: '统计资料中心 - THUMB队友论坛', html: forumShell({ content }) }
}

export function forumRecentPage() {
  const content = `
    <div class="forum-crumb"><a href="#/forum">THUMB队友论坛</a> › 最新文章</div>
    <div class="forum-banner">最新文章</div>
    ${forum.recent
      .map(
        (r) => `
      <div class="recent-post">
        <div class="recent-title"><a href="#/forum">${esc(r.subject)}</a>
          <span class="muted">${esc(r.board)}</span></div>
        <div class="muted">于: ${esc(r.date)}　发表者 ${esc(r.author)}　最后发表由 ${esc(r.lastBy)}</div>
        ${r.excerpt ? `<p>${esc(r.excerpt)}</p>` : ''}
      </div>`
      )
      .join('')}`
  return { title: '最新文章 - THUMB队友论坛', html: forumShell({ content }) }
}
