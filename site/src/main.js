import { initRouter, parseHash } from './router.js'
import {
  homePage, newsListPage, articlePage, introPage, fundPage, conductorsPage,
  contactPage, registerPage, searchPage, loginPage, notFound, aboutPage,
} from './pages/main.js'
import {
  forumIndexPage, forumBoardPage, forumTopicPage, forumStatsPage, forumRecentPage,
} from './pages/forum.js'
import { galleryIndexPage, galleryAlbumPage, galleryPicPage } from './pages/gallery.js'

const routes = [
  [/^\/$/, () => homePage()],
  [/^\/intro$/, () => introPage()],
  [/^\/news$/, () => newsListPage()],
  [/^\/news\/(.+)$/, (m) => articlePage(m[1])],
  [/^\/fund$/, () => fundPage()],
  [/^\/fund\/(.+)$/, (m) => articlePage(m[1])],
  [/^\/conductors$/, () => conductorsPage()],
  [/^\/contact$/, () => contactPage()],
  [/^\/register$/, () => registerPage()],
  [/^\/search$/, () => searchPage()],
  [/^\/login$/, () => loginPage()],
  [/^\/forum$/, () => forumIndexPage()],
  [/^\/forum\/stats$/, () => forumStatsPage()],
  [/^\/forum\/recent$/, () => forumRecentPage()],
  [/^\/forum\/board\/(\w+)$/, (m) => forumBoardPage(m[1])],
  [/^\/forum\/topic\/(\w+)$/, (m) => forumTopicPage(m[1])],
  [/^\/gallery$/, () => galleryIndexPage()],
  [/^\/gallery\/album\/(\w+)$/, (m) => galleryAlbumPage(m[1])],
  [/^\/gallery\/pic\/(\w+)\/([\w-]+)$/, (m) => galleryPicPage(m[1], m[2])],
  [/^\/about$/, () => aboutPage()],
]

function render() {
  const { path } = parseHash()
  let page = null
  for (const [re, fn] of routes) {
    const m = path.match(re)
    if (m) {
      page = fn(m)
      break
    }
  }
  if (!page) page = notFound()

  const app = document.getElementById('app')
  app.innerHTML = page.html
  document.title = page.title ? `${page.title} - 清华大学军乐队队友的家` : '清华大学军乐队队友的家'
  window.scrollTo(0, 0)
  if (typeof page.mount === 'function') page.mount()
}

initRouter(render)
