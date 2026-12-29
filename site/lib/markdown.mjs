/**
 * Markdown to HTML for the documents of the repository.
 *
 * Raw HTML is off: a document cannot inject markup. The two harmless forms used by the documents are handled apart:
 * empty anchors (`<a id="x"></a>`, `<a name="x"></a>`) become ids, everything else is shown as text.
 * Mermaid blocks keep their source in the page; assets/diagrams.js draws them, and the source stays readable without it.
 */
import MarkdownIt from 'markdown-it'

export const escapeHtml = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c])

/** Heading anchor computed as GitHub does, so that links between documents keep working. */
export const slugify = (text) =>
  text.toLowerCase().trim().replace(/[^\p{L}\p{M}\p{N}\p{Pc}\- ]/gu, '').replace(/ /g, '-')

const md = new MarkdownIt({ html: false, linkify: false })

/** A line that holds only a mark such as `<!-- cases:start -->` shows nothing, as on GitHub. Any other comment stays visible text. */
md.block.ruler.before('paragraph', 'mark', (state, line, end, silent) => {
  if (!/^<!-- [a-z]+:[a-z]+ -->$/.test(state.src.slice(state.bMarks[line] + state.tShift[line], state.eMarks[line]).trim())) return false
  if (!silent) state.line = line + 1
  return true
}, { alt: ['paragraph'] })

md.inline.ruler.before('html_inline', 'anchor', (state, silent) => {
  const m = /^<a (?:id|name)="([\w.-]+)"><\/a>/.exec(state.src.slice(state.pos))
  if (!m) return false
  if (!silent) state.push('anchor', '', 0).meta = m[1]
  state.pos += m[0].length
  return true
})
md.renderer.rules.anchor = (tokens, i) => `<span id="${escapeHtml(tokens[i].meta)}"></span>`
md.renderer.rules.table_open = () => '<div class="table-wrap" tabindex="0"><table>\n'
md.renderer.rules.table_close = () => '</table></div>\n'

const fence = md.renderer.rules.fence
md.renderer.rules.fence = (tokens, i, options, env, self) => {
  if (tokens[i].info.trim() !== 'mermaid') return fence(tokens, i, options, env, self)
  return diagram(tokens[i].content, env.label)
}

/** French typography: no line break before “? ! : ; »” nor after “«”. */
export const nbsp = (s) => s.replace(/ ([?!:;»])/g, '\u00a0$1').replace(/« /g, '«\u00a0')

/** Figure holding the source of one Mermaid diagram. */
export const diagram = (source, label = 'Diagram') =>
  `<figure class="diagram" aria-label="${escapeHtml(label)}"><pre class="mermaid-source">${escapeHtml(source.trim())}</pre></figure>\n`

/** Plain text of a run of inline tokens. */
const plain = (token) => (token.children ?? []).map((t) => (['text', 'code_inline'].includes(t.type) ? t.content : t.type === 'softbreak' ? ' ' : '')).join('')

/**
 * Render one document.
 * @param {string} source Markdown text
 * @param {{link?: (href: string) => string, label?: string}} options `link` rewrites every link and image target
 * @returns {{html: string, title: string, headings: {level: number, text: string, id: string}[], text: string}}
 */
export function render(source, { link = (h) => h, label } = {}) {
  const env = { label }
  const tokens = md.parse(source, env)
  const headings = []
  const seen = new Map()
  const words = []
  tokens.forEach((token, i) => {
    if (token.type === 'heading_open') {
      const text = plain(tokens[i + 1])
      const base = slugify(text)
      const n = seen.get(base) ?? 0
      seen.set(base, n + 1)
      const id = n ? `${base}-${n}` : base
      token.attrSet('id', id)
      headings.push({ level: Number(token.tag[1]), text, id })
    }
    if (token.type === 'inline') words.push(plain(token))
    for (const child of token.children ?? []) {
      if (child.type === 'link_open') {
        const href = link(child.attrGet('href'))
        child.attrSet('href', href)
        if (/^https?:/.test(href)) child.attrSet('rel', 'noopener')
      }
      if (child.type === 'image') child.attrSet('src', link(child.attrGet('src')))
    }
  })
  return { html: md.renderer.render(tokens, md.options, env), title: headings[0]?.text ?? '', headings, text: words.join(' ') }
}

/** One line of Markdown (bold, code, links) without a surrounding paragraph. */
export const inline = (text) => md.renderInline(text)
