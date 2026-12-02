import { esc, site, news, fund, articleById, excerpt, demoNotice } from '../lib.js'
import { mamboShell, contentHeading, mountMambo, footerNav } from '../ui.js'

const sortedNews = [...news].sort((a, b) => (a.date < b.date ? 1 : -1))

function articleCard(a, { withBody = true } = {}) {
  const body = withBody
    ? (a.paras || []).map((p) => `<p>${esc(p)}</p>`).join('')
    : excerpt(a, 150)
  return `
  <article class="article">
    <h2 class="article-title"><a href="#/news/${esc(a.id)}">${esc(a.title)}</a></h2>
    <div class="article-meta">作者：${esc(a.author || '管理员')}
      <span class="article-date">${esc(a.date)}</span></div>
    <div class="article-body">${withBody ? body : `<p>${esc(body)}</p>`}</div>
    ${
      withBody
        ? `<div class="article-updated">最近更新 ( ${esc(a.date)} )</div>`
        : `<div class="article-more"><a href="#/news/${esc(a.id)}">阅读全文 &gt;&gt;</a></div>`
    }
  </article>`
}

export function homePage() {
  const shown = sortedNews.slice(0, 4)
  const content = `
    <div class="news-grid">
      ${shown.map((a) => articleCard(a, { withBody: false })).join('')}
    </div>
    <div class="pager">第 1 - 4 共 ${sortedNews.length}　
      <a href="#/news">更多...</a>　
      <span class="pager-nav">&lt;&lt; 第一页　&lt; 上一页　1　<a href="#/news">下一页 &gt;</a></span>
    </div>
    <div class="announce-line"><a href="#/news/news-forum-open">THUMB论坛开通、相册开通</a></div>`
  return {
    title: '首页',
    html: mamboShell({ active: '/', crumbs: [{ text: '首页' }], content }),
    mount: mountMambo,
  }
}

export function newsListPage() {
  const content = `
    ${contentHeading('THUMB新闻')}
    ${sortedNews
      .map(
        (a) => `
      <div class="news-row">
        <h2 class="article-title"><a href="#/news/${esc(a.id)}">${esc(a.title)}</a></h2>
        <div class="article-meta">作者：${esc(a.author || '管理员')}<span class="article-date">${esc(
          a.date
        )}</span></div>
        <p class="news-excerpt">${esc(excerpt(a, 160)) || '（正文未存档）'}</p>
      </div>`
      )
      .join('')}
    <div class="pager">共 ${sortedNews.length} 条</div>`
  return {
    title: 'THUMB新闻',
    html: mamboShell({
      active: '/news',
      crumbs: [{ text: '首页', route: '/' }, { text: 'THUMB新闻' }],
      content,
    }),
    mount: mountMambo,
  }
}

export function articlePage(id) {
  const a = articleById(id)
  if (!a) return notFound()
  const back = a.section === 'fund' ? '#/fund' : '#/news'
  const backText = a.section === 'fund' ? '返回基金首页' : '返回'
  const content = `
    ${contentHeading(a.title)}
    <div class="article-meta">作者：${esc(a.author || '管理员')}
      <span class="article-date">${esc(a.date)}</span></div>
    <div class="article-body big">${
      (a.paras || []).map((p) => `<p>${esc(p)}</p>`).join('') || '<p class="muted">（该页正文未存档，仅保留标题）</p>'
    }</div>
    <div class="article-updated">最近更新 ( ${esc(a.date)} )</div>
    <div class="backlink"><a href="${back}">${esc(backText)}</a></div>`
  return {
    title: a.title,
    html: mamboShell({
      active: a.section === 'fund' ? '/fund' : a.section === 'intro' ? '/intro' : '/news',
      crumbs: [
        { text: '首页', route: '/' },
        a.section === 'fund'
          ? { text: '周乃森音乐教育基金', route: '/fund' }
          : { text: 'THUMB新闻', route: '/news' },
        { text: a.title },
      ],
      content,
    }),
    mount: mountMambo,
  }
}

export function introPage() {
  const a = articleById('intro')
  const content = `
    ${contentHeading(a.title)}
    <div class="article-meta">作者：${esc(a.author)}<span class="article-date">${esc(a.date)}</span></div>
    <div class="article-body big">${(a.paras || []).map((p) => `<p>${esc(p)}</p>`).join('')}</div>
    <div class="article-updated">最近更新 ( ${esc(a.date)} )</div>`
  return {
    title: a.title,
    html: mamboShell({
      active: '/intro',
      crumbs: [{ text: '首页', route: '/' }, { text: '军乐队介绍' }],
      content,
    }),
    mount: mountMambo,
  }
}

export function fundPage() {
  const items = fund
    .map(
      (a) => `
      <li>
        <a href="#/fund/${esc(a.id)}">${esc(a.title)}</a>
        <span class="fund-meta">${esc(a.author)} · ${esc(a.date)}</span>
      </li>`
    )
    .join('')
  const content = `
    ${contentHeading('周乃森音乐教育基金')}
    <p class="fund-lead">${esc(site.fund.promo)}</p>
    <ul class="fund-list">${items}</ul>
    <div class="fund-note">
      <p>周乃森先生（1921–2004）在清华执教近五十年，是清华军乐队历史上最重要的指导老师之一。
      2006 年 7 月，军乐队历届队友倡议设立“周乃森音乐教育基金”，2006 年 10 月 15 日举行启动仪式。</p>
    </div>`
  return {
    title: '周乃森音乐教育基金',
    html: mamboShell({
      active: '/fund',
      crumbs: [{ text: '首页', route: '/' }, { text: '周乃森音乐教育基金' }],
      content,
    }),
    mount: mountMambo,
  }
}

export function conductorsPage() {
  const subpages = [
    { file: 'conductorcym.html', label: 'conductorcym' },
    { file: 'conductormld.html', label: 'conductormld' },
    { file: 'conductorzhc.html', label: 'conductorzhc' },
    { file: 'conductorzhf.html', label: 'conductorzhf' },
  ]
  const data = {
    title: '清华大学军乐队指挥介绍',
    paras: [
      '周乃森先生',
      '中国著名管乐教育家。1941年毕业于燕京大学，曾任全国音协天津新歌合唱团指挥。1955年曾任北京市大学生国庆仪仗军乐团总指挥。自1953年起至1998年，周乃森先生担任乐队的指挥兼乐器指导老师，为乐队做出卓越贡献。',
      '他几十年如一日辛勤耕耘，悉心培养出了一代又一代清华军乐学子，他们中的不少人现在已经是中科院、工程院院士，或者是清华大学知名教授、教师，以及中央或者地方的高层领导。周先生在1998年时因病退休，2004年病逝。',
    ],
  }
  const content = `
    ${contentHeading(data.title)}
    <div class="conductor-hero">
      <img src="${'assets/placeholders/photo.png'}" alt="周乃森先生照片（原图未存档，占位）" width="240" height="180" />
      <div class="conductor-text">
        <h2>周乃森先生</h2>
        ${data.paras.slice(1).map((p) => `<p>${esc(p)}</p>`).join('')}
      </div>
    </div>
    <h3 class="section-sub">其他指挥介绍（原站子页面，未存档）</h3>
    <div class="conductor-grid">
      ${subpages
        .map(
          (s) => `
        <div class="conductor-card">
          <img src="assets/placeholders/thumb.png" alt="占位" width="100" height="75" />
          <div>${esc(s.file)}</div>
          <div class="muted">未存档，占位</div>
        </div>`
        )
        .join('')}
    </div>
    <div class="article-updated">原站子页面：conductors/conductor.html（本页正文已完整存档）</div>`
  return {
    title: '乐队指挥',
    html: mamboShell({
      active: '/conductors',
      crumbs: [{ text: '首页', route: '/' }, { text: '乐队指挥' }],
      content,
    }),
    mount: mountMambo,
  }
}

export function contactPage() {
  const c = site.contact
  const content = `
    ${contentHeading('关于我们')}
    <table class="contact-table">
      <tr><th>联系人</th><td>${esc(c.name)}</td></tr>
      <tr><th>单位</th><td>${esc(c.org)}</td></tr>
      <tr><th>地址</th><td>${esc(c.address.join(' · '))}</td></tr>
      <tr><th>电话</th><td>${esc(c.phone)}</td></tr>
    </table>
    <p class="contact-welcome">${esc(c.welcome)}</p>
    <h3 class="section-sub">发送 Email 给联系人</h3>
    <form class="contact-form" onsubmit="return false">
      <label>请输入您的名字：<input name="name" /></label>
      <label>请输入您的 email 地址：<input name="email" /></label>
      <label>标题：<input name="subject" /></label>
      <label>请输入您的消息内容：<textarea name="msg" rows="5"></textarea></label>
      <label class="check"><input type="checkbox" /> 把此消息复制一份到您自己的 Email 地址</label>
      <div class="form-actions"><button type="submit">发送</button>
        <a href="#/">返回</a></div>
    </form>`
  return {
    title: '联系我们',
    html: mamboShell({
      active: '/contact',
      crumbs: [{ text: '首页', route: '/' }, { text: '联系我们' }],
      content,
    }),
    mount: () => {
      mountMambo()
      const f = document.querySelector('.contact-form')
      if (f) f.addEventListener('submit', (e) => { e.preventDefault(); demoNotice('发送 Email') })
    },
  }
}

export function registerPage() {
  const content = `
    ${contentHeading('新队友登记注册')}
    <p class="muted">原站“新队友登记注册”指向论坛（SMF）的注册页。以下按存档还原注册页外观；提交不会写入任何数据库。</p>
    <form class="register-form" onsubmit="return false">
      <fieldset>
        <legend>注册一个账号</legend>
        <label>用户名：<input name="user" /></label>
        <label>Email：<input name="email" /></label>
        <label>密码：<input type="password" name="pass" /></label>
        <label>验证密码：<input type="password" name="pass2" /></label>
        <label>队别 / 年级：<input name="grade" placeholder="如：二队 / 98级" /></label>
        <label class="check"><input type="checkbox" /> 我已阅读并同意论坛规则</label>
      </fieldset>
      <div class="form-actions"><button type="submit">注册</button>
        <a href="#/forum">返回论坛</a></div>
    </form>`
  return {
    title: '新队友登记注册',
    html: mamboShell({
      active: '/register',
      crumbs: [{ text: '首页', route: '/' }, { text: '新队友登记注册' }],
      content,
    }),
    mount: () => {
      mountMambo()
      const f = document.querySelector('.register-form')
      if (f) f.addEventListener('submit', (e) => { e.preventDefault(); demoNotice('注册账号') })
    },
  }
}

export function searchPage() {
  const content = `
    ${contentHeading('搜索')}
    <form class="search-form" onsubmit="return false">
      <label>搜索关键词：<input name="q" /></label>
      <div class="radios">
        <label><input type="radio" name="mode" checked /> 任意关键词</label>
        <label><input type="radio" name="mode" /> 所有关键词</label>
        <label><input type="radio" name="mode" /> 精确短语</label>
      </div>
      <label>排序：
        <select>
          <option>新的排在前面</option>
          <option>旧的排在前面</option>
          <option>最流行的</option>
          <option>字母顺序</option>
        </select>
      </label>
      <div class="form-actions"><button type="submit">搜索</button></div>
    </form>
    <div class="search-results muted">（原站搜索由后台组件提供，复刻版未实现结果检索）</div>`
  return {
    title: '搜索',
    html: mamboShell({
      active: '/search',
      crumbs: [{ text: '首页', route: '/' }, { text: '搜索' }],
      content,
    }),
    mount: () => {
      mountMambo()
      const f = document.querySelector('.search-form')
      if (f) f.addEventListener('submit', (e) => { e.preventDefault(); demoNotice('站内搜索') })
    },
  }
}

export function loginPage() {
  const content = `
    ${contentHeading('用户登录')}
    <form class="login-big" onsubmit="return false">
      <label>${esc(site.login.username)}：<input name="u" /></label>
      <label>${esc(site.login.password)}：<input type="password" name="p" /></label>
      <label class="check"><input type="checkbox" /> ${esc(site.login.remember)}</label>
      <div class="form-actions"><button type="submit">${esc(site.login.submit)}</button></div>
    </form>
    <p class="muted">原站登录后无存档页面（无会员中心快照）。按复刻约定：保留登录入口，登录后内容留空。</p>
    <ul class="alt-login">
      <li><a href="#/forum">论坛登录</a>（SMF）</li>
      <li><a href="#/gallery">相册登录</a>（Coppermine）</li>
      <li><a href="#/register">注册新账号</a></li>
    </ul>`
  return {
    title: '用户登录',
    html: mamboShell({
      active: '/login',
      crumbs: [{ text: '首页', route: '/' }, { text: '用户登录' }],
      content,
    }),
    mount: () => {
      mountMambo()
      const f = document.querySelector('.login-big')
      if (f) f.addEventListener('submit', (e) => { e.preventDefault(); demoNotice('用户登录') })
    },
  }
}

export function notFound() {
  const content = `
    ${contentHeading('页面不存在')}
    <p>你访问的页面在 2006 年的存档里不存在。可以回到 <a href="#/">首页</a> 或去 <a href="#/news">THUMB新闻</a>。</p>`
  return {
    title: '页面不存在',
    html: mamboShell({ active: '/', crumbs: [{ text: '首页', route: '/' }, { text: '404' }], content }),
    mount: mountMambo,
  }
}

export function aboutPage() {
  const content = `
    ${contentHeading('关于本复刻')}
    <div class="article-body big">
      <p>本站点是 <b>清华大学军乐队（THUMB）2006 年老官网</b>的纯前端复刻。
      原站地址为 <code>http://www.thumb.org.cn</code>（实际入口 <code>www.thumb.org.cn:8081/thumb/</code>），
      域名后来被他人占用，原站已无法访问。</p>
      <p>复刻依据全部来自 <b>Internet Archive Wayback Machine</b> 在 2006-10-23 ~ 2006-12-03 期间的抓取：
      共 200 条抓取记录、121 个唯一 URL，包括主站（Mambo CMS）、论坛（SMF 1.0.3）与相册（Coppermine）。</p>
      <h3 class="section-sub">复刻原则</h3>
      <ul>
        <li>文字内容均取自存档原始字节，未改写；主站与论坛为 GB2312，相册为 UTF-8。</li>
        <li>论坛与相册有存档的部分照原样还原；未存档的页面、图片用占位符（灰色占位图 + 原文件名）。</li>
        <li>登录/注册等需要后台的页面只还原外观，提交不会发送到任何服务器。</li>
        <li>主站/论坛为 780px 固定宽度、相册为自适应宽度，配色与字号按原模板 CSS 还原。</li>
      </ul>
      <h3 class="section-sub">技术栈</h3>
      <p>Vite + 原生 JavaScript（hash 路由，无框架）+ 手写 CSS。数据从存档 HTML 自动抽取生成
      <code>src/data/*.json</code>；构建产物可直接静态托管。</p>
      <h3 class="section-sub">资料存档</h3>
      <p>抓取脚本、原始字节、页面清单、缺失清单都保存在项目仓库的
      <code>HistoricalRecord/</code> 目录，可追溯每个页面来自哪一次快照。</p>
      <p class="muted">缺失资源示例：站点 logo、顶部 banner、乐队指挥的 4 个子页面、论坛 42 个主题图标、
      相册大部分原图与缩略图。</p>
    </div>`
  return {
    title: '关于本复刻',
    html: mamboShell({
      active: '/about',
      crumbs: [{ text: '首页', route: '/' }, { text: '关于本复刻' }],
      content,
    }),
    mount: mountMambo,
  }
}
