import articles from './data/articles.json'
import forum from './data/forum.json'
import gallery from './data/gallery.json'
import site from './data/site.json'

export { articles, forum, gallery, site }

export const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  })[c])

export const bySection = (section) => articles.filter((a) => a.section === section)
export const articleById = (id) => articles.find((a) => a.id === id)

export const news = bySection('news')
export const fund = bySection('fund')
export const intro = bySection('intro')[0]

export const excerpt = (a, n = 120) => {
  const text = (a.paras || []).join(' ').replace(/\s+/g, ' ').trim()
  return text.length > n ? text.slice(0, n) + '……' : text
}

export const fmtDate = (d) => d || ''

// 缺失图片占位
export const PH = {
  logo: 'assets/placeholders/logo.png',
  banner: 'assets/placeholders/banner.png',
  smflogo: 'assets/placeholders/smflogo.png',
  thumb: 'assets/placeholders/thumb.png',
  photo: 'assets/placeholders/photo.png',
  avatar: 'assets/placeholders/avatar.png',
}

// 通用弹窗：登录/注册/留言等“演示模式”提示
export function demoNotice(what) {
  window.alert(
    `【复刻说明】\n\n这是 2006 年老站的静态复刻。\n“${what}”在原站需要后台服务，此处仅还原页面外观，提交不会发送到任何服务器。`
  )
}
