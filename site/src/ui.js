import { esc, site, PH, demoNotice } from './lib.js'

const nav = site.nav

export function sidebar(active) {
  const menu = nav
    .map(
      (n) =>
        `<li class="${n.route === active ? 'active' : ''}"><a href="#${n.route}">${esc(n.text)}</a></li>`
    )
    .join('')

  const rss = site.sidebar.rss
    .map(
      (r) =>
        `<a href="#/news" class="rss" title="${esc(r.label)}"><img src="${r.icon}" alt="${esc(
          r.label
        )}" width="36" height="14" /></a>`
    )
    .join('')

  const digits = site.sidebar.counter
    .map((d) => `<span class="digit">${esc(d)}</span>`)
    .join('')

  return `
  <div class="module">
    <div class="module-title">主菜单</div>
    <ul class="menu">${menu}</ul>
  </div>

  <div class="module">
    <div class="module-title">用户登录</div>
    <form class="login-form" onsubmit="return false">
      <label>${esc(site.login.username)}<input type="text" name="username" autocomplete="off" /></label>
      <label>${esc(site.login.password)}<input type="password" name="password" autocomplete="off" /></label>
      <div class="remember"><input type="checkbox" id="remember" /><label for="remember">${esc(
        site.login.remember
      )}</label></div>
      <button type="submit">${esc(site.login.submit)}</button>
      <a class="forgot" href="#/login">${esc(site.login.forgot)}</a>
    </form>
  </div>

  <div class="module">
    <div class="module-title">新闻联合</div>
    <div class="rss-row">${rss}</div>
  </div>

  <div class="module">
    <div class="module-title">在线调查</div>
    <div class="online muted">（原站投票模块，投票数据未存档）</div>
  </div>

  <div class="module">
    <div class="module-title">在线情况</div>
    <div class="online">${esc(site.sidebar.online)}</div>
  </div>

  <div class="module">
    <div class="module-title">计数器</div>
    <div class="counter">${digits}</div>
  </div>

  <div class="fund-promo">
    <a href="#/fund">${esc(site.sidebar.fundPromo)}</a>
  </div>`
}

export function breadcrumb(items) {
  // items: [{text, route}]，最后一项不可点
  const parts = items.map((it, i) => {
    if (i === items.length - 1 || !it.route) return `<span>${esc(it.text)}</span>`
    return `<a href="#${it.route}">${esc(it.text)}</a>`
  })
  return `<div class="breadcrumb">
    <div class="bc-left"><span class="where">您现在的位置：</span>${parts.join(
      '<span class="sep">›</span>'
    )}</div>
    <span class="bc-date">${esc(site.date)}</span>
  </div>`
}

export function footerNav() {
  return nav.map((n) => `: <a href="#${n.route}">${esc(n.text)}</a>`).join(' ') + ' :'
}

export function mamboShell({ active, crumbs, content, wideTitle }) {
  return `
  <div class="mambo-root">
    <div class="page">
      <header class="site-top">
        <a class="logo" href="#/"><img src="${PH.logo}" alt="THUMB 站点 logo（原图未存档，占位）" width="380" height="56" /></a>
        <div class="top-right">
          <div class="toolbar">
            <span class="today">${esc(site.date)}</span>
            <nav>${site.toolbar
              .map((t) => `<a href="${t.href}">[ ${esc(t.text)} ]</a>`)
              .join(' ')}</nav>
          </div>
          <div class="banner"><img src="${PH.banner}" alt="广告位（原图未存档，占位）" width="300" height="60" /></div>
        </div>
      </header>
      ${crumbs ? breadcrumb(crumbs) : ''}
      <div class="cols">
        <aside class="sidebar">${sidebar(active)}</aside>
        <main class="content">${content}</main>
      </div>
      <footer class="site-footer">
        <div class="footer-nav">${footerNav()}</div>
        <div class="copyright">${esc(site.copyright)}</div>
        <div class="slogan">${esc(site.slogan)}</div>
        <div class="replica-note">本站为 2006 年存档的纯前端复刻 · <a href="#/about">复刻说明</a></div>
      </footer>
    </div>
  </div>`
}

export function contentHeading(title) {
  return `<h1 class="contentheading">${esc(title)}</h1>`
}

export function mountMambo() {
  // 侧栏登录表单：演示模式
  const form = document.querySelector('.login-form')
  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault()
      demoNotice('用户登录')
    })
  }
}
