import { esc, gallery, PH } from '../lib.js'

const arrow = '<img src="assets/gallery/orange_carret.gif" alt="" width="8" height="8" />'

const topNav = [
  ['#/', 'THUMB首页'],
  ['#/forum', '论坛首页'],
  ['#/gallery', '相册首页'],
  ['#/gallery', '上传图片'],
  ['#/login', '登录'],
].map(([href, text]) => `<a href="${href}">${esc(text)}</a>`).join(' ' + arrow + ' ')

const secondNav = [
  ['#/gallery', '相册目录'],
  ['#/gallery', '最新上传'],
  ['#/gallery', '最新留言'],
  ['#/gallery', '热门图片'],
  ['#/gallery', '最高评分'],
  ['#/gallery', '我的最爱'],
  ['#/search', '搜索'],
].map(([href, text]) => `<a href="${href}">${esc(text)}</a>`).join(' ' + arrow + ' ')

export function galleryShell({ content, title = 'THUMB 相册' }) {
  return `
  <div class="gallery-root">
    <div class="gallery-outer">
      <div class="gallery-card">
        <h1>THUMB 相册</h1>
        <h3>用图片见证军乐队的风雨历程，用图片记录我们的军韵生活！</h3>
        <div class="gallery-nav">${topNav}</div>
        <div class="gallery-nav small">${secondNav}</div>
        ${content}
        <div class="gallery-footer">Powered by Coppermine Photo Gallery
          <span class="g-replica"><a href="#/about">· 关于本复刻</a></span></div>
      </div>
    </div>
  </div>`
}

function albumCard(a) {
  const href = a.id ? `#/gallery/album/${a.id}` : '#/gallery'
  const thumb = a.id
    ? `<img src="${PH.thumb}" alt="${esc(a.name)} 缩略图（原图未存档，占位）" width="100" height="75" />`
    : `<img src="${PH.thumb}" alt="占位" width="100" height="75" />`
  return `
  <div class="album-card">
    <a href="${href}" class="album-thumb">${thumb}</a>
    <div class="album-info">
      <a href="${href}">${esc(a.name)}</a>
      <div class="muted">${a.count ? a.count + ' 张影像' : '0 张影像'}${
        a.latest ? '，最新影像于 ' + esc(a.latest) : ''
      }</div>
      ${a.owner ? `<div class="muted">${esc(a.owner)}${a.albums ? ' · ' + a.albums + ' 个相册' : ''}</div>` : ''}
    </div>
  </div>`
}

export function galleryIndexPage() {
  const s = gallery.summary
  const cats = gallery.categories
    .map(
      (c) => `
      <tr><td colspan="3" class="g-cat">${esc(c.name)}
        <span class="g-cat-count">${c.albums.length} 个相册 / ${c.albums.reduce(
        (n, a) => n + (a.count || 0),
        0
      )} 张影像</span></td></tr>
      <tr><td colspan="3" class="g-albums">
        <div class="album-grid">${c.albums.map(albumCard).join('')}</div>
        ${c.desc ? `<div class="muted g-album-desc">${esc(c.desc)}</div>` : ''}
      </td></tr>`
    )
    .join('')

  const uploads = gallery.latestUploads
    .map(
      (u) => `
      <div class="upload-card">
        <img src="${u.thumb ? 'assets/gallery/thumbs/' + esc(u.thumb) : PH.thumb}"
             alt="${esc(u.title)}（${u.thumb ? '存档缩略图' : '原图未存档，占位'}）"
             width="100" height="75" />
        <div class="upload-title">${esc(u.title)}</div>
        ${u.desc ? `<div class="muted small">${esc(u.desc)}</div>` : ''}
        <div class="muted small">${esc(u.date)}</div>
      </div>`
    )
    .join('')

  const comments = gallery.comments
    .slice(0, 6)
    .map(
      (c) => `
      <div class="g-comment">
        <b>${esc(c.image)}</b> <span class="muted">${esc(c.date)}</span>
        <span class="g-comment-author">${esc(c.author)}</span>：${esc(c.text)}
      </div>`
    )
    .join('')

  const content = `
    <table class="g-table">
      <tr class="g-head"><td>类别</td><td>相册</td><td>图片</td></tr>
      ${cats}
    </table>
    <div class="g-statline">${s.images} 张影像于 ${s.albums} 个相册及 ${s.categories} 个类别,
      有 ${s.comments} 个留言, 被查看 ${s.views} 次</div>

    <div class="g-section-title">最新上传</div>
    <div class="upload-grid">${uploads}</div>

    <div class="g-section-title">最新留言</div>
    <div class="g-comments">${comments}</div>`
  return { title: 'THUMB 相册 - 相册首页', html: galleryShell({ content }) }
}

export function galleryAlbumPage(id) {
  const album = gallery.albums[id]
  if (!album) {
    const content = `
      <div class="g-crumb"><a href="#/gallery">相册首页</a> › 相册 #${esc(id)}</div>
      <div class="g-empty">
        <p><b>该相册页未存档。</b></p>
        <p>原站共有 16 个相册，Wayback 只留下了其中 5 个（id 9–13）的列表页。其余相册按复刻约定用占位。</p>
        <p><a href="#/gallery">« 返回相册首页</a></p>
      </div>`
    return { title: '相册 - THUMB 相册', html: galleryShell({ content }) }
  }
  const cell = (im) => `
      <td class="g-thumb">
        <a href="#/gallery/pic/${esc(id)}/${im.pos}">
          <img src="${im.thumb ? 'assets/gallery/thumbs/' + esc(im.thumb) : PH.thumb}"
               alt="${esc(im.caption || im.file)}" width="100" height="75" />
        </a>
        <div class="thumb-caption">${esc(im.caption || '')}</div>
        <div class="muted small">${esc(im.file)} · ${esc(im.views)} 次查看</div>
      </td>`
  const rows = []
  for (let i = 0; i < album.images.length; i += 4) {
    rows.push(`<tr>${album.images.slice(i, i + 4).map(cell).join('')}</tr>`)
  }
  const content = `
    <div class="g-crumb"><a href="#/gallery">相册首页</a> › ${esc(album.name)}</div>
    <div class="g-album-title">${esc(album.name)}</div>
    <div class="muted">${album.count ? album.count + ' 张影像' : ''}${
    album.desc ? '　' + esc(album.desc) : ''
  }　（已存档 ${album.images.length} 张的标题，原图多数未存档）</div>
    <table class="g-thumbs">${rows.join('')}</table>
    <div class="g-pager">${album.images.length} 张图片　|　<a href="#/gallery">返回相册目录</a></div>`
  return { title: `${album.name} - THUMB 相册`, html: galleryShell({ content }) }
}

export function galleryPicPage(albumId, pos) {
  const album = gallery.albums[albumId]
  const num = Number(pos)
  const im = album && album.images.find((x) => Number(x.pos) === num)
  if (!im) {
    return galleryAlbumPage(albumId)
  }
  const comments = gallery.comments.filter((c) => c.image === im.caption)
  const content = `
    <div class="g-crumb"><a href="#/gallery">相册首页</a> ›
      <a href="#/gallery/album/${esc(albumId)}">${esc(album.name)}</a> › ${esc(im.caption || im.file)}</div>
    <div class="g-pic">
      <img src="${im.thumb ? 'assets/gallery/thumbs/' + esc(im.thumb) : PH.photo}"
           alt="${esc(im.caption || im.file)}" class="g-pic-img" />
    </div>
    <div class="g-pic-info">
      <div class="g-pic-title">${esc(im.caption || im.file)}</div>
      <div>文件名称：${esc(im.file)}</div>
      <div>查看次数：${esc(im.views)} 次</div>
      <div class="muted">${im.thumb ? '（显示的是 Wayback 存档的缩略图；原图未存档）' : '（原图未存档，此为占位图）'}</div>
    </div>
    ${
      comments.length
        ? `<div class="g-section-title">留言</div>${comments
            .map(
              (c) =>
                `<div class="g-comment"><b>${esc(c.author)}</b> <span class="muted">${esc(
                  c.date
                )}</span>：${esc(c.text)}</div>`
            )
            .join('')}`
        : ''
    }
    <div class="g-pager"><a href="#/gallery/album/${esc(albumId)}">« 返回 ${esc(album.name)}</a></div>`
  return { title: `${im.caption || im.file} - THUMB 相册`, html: galleryShell({ content }) }
}
