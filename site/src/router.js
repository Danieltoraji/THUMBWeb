// 极简 hash 路由：所有页面都在 index.html 内渲染，兼容静态托管
export function parseHash() {
  let raw = location.hash.replace(/^#/, '') || '/'
  if (!raw.startsWith('/')) raw = '/' + raw
  const [path, qs] = raw.split('?')
  return { path, query: new URLSearchParams(qs || '') }
}

export function go(path) {
  location.hash = path
}

export function initRouter(render) {
  window.addEventListener('hashchange', render)
  render()
}
