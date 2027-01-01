/** Which documents the site publishes, how their two languages pair up, and where their links lead. */
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs'
import path from 'node:path'

export const REPO = 'https://github.com/mo0ogly/swarm-lite'

/** Sections of the documentation, in reading order. A document goes to the first section that matches. */
export const SECTIONS = [
  { id: 'start', fr: 'Démarrer', en: 'Get started', match: /^(README|INSTALL)\b/ },
  { id: 'cases', fr: 'Les cas', en: 'The cases', match: /^docs\/campaigns\/(README|cases\/|historical|qualification|methodology)/ },
  { id: 'concepts', fr: 'Architecture et contrats', en: 'Architecture and contracts', match: /^docs\/(orchestration|CONTROLLED|VERIFIED|events|evidence|agent-contract|test-map|release)/ },
  { id: 'retex', fr: 'Retours d’expérience', en: 'Lessons learned', match: /^docs\/(retex|campaigns\/repetitions)/ },
  { id: 'lab', fr: 'Laboratoire, règles et méthodes', en: 'Lab, rules and methods', match: /^(integrations|rules|skills)\// },
  { id: 'method', fr: 'Méthode des campagnes', en: 'Campaign method', match: /^campaigns\/([A-Z][^/]*|probes\/[^/]*|launchers\/[^/]*)$/ },
  { id: 'schemas', fr: 'Schémas des essais', en: 'Trial diagrams', match: /^campaigns\/schemas\// },
  { id: 'reports', fr: 'État, audit et rapports', en: 'Status, audit and reports', match: /^campaigns\/(results|observations)\// },
  { id: 'protocols', fr: 'Protocoles figés', en: 'Frozen protocols', match: /^campaigns\/protocols\// },
  { id: 'project', fr: 'Vie du projet', en: 'Project', match: /^(CHANGELOG|CONTRIBUTING|SECURITY)/ },
]

// Left on GitHub: working notes between reviewers, texts and answers of the blind readings, instructions for agents, and tables generated for each run.
const LEFT_OUT = [/^campaigns\/(review|readings)\//, /^(AGENTS|CLAUDE)\.md$/, /^\.github\//, /^campaigns\/(guards|p1_09)\//, /^campaigns\/results\/.+\/(resultats|RESULTATS|AGREGAT|PROTOCOL.*|protocol.*)\.md$/, /^campaigns\/results\/[^/]+\/[^/]+\//, /^site\//]
const FRENCH_ONLY = /^(campaigns\/(results|protocols|RECETTE)|docs\/(release-readiness|campaigns\/repetitions\/|campaigns\/(historical|qualification)))/
const BOTH = /^(campaigns\/launchers\/|CONTRIBUTING|SECURITY|CHANGELOG|docs\/campaigns\/cases\/|integrations\/hooks|skills\/|docs\/release-readiness)/

/** Every Markdown file under root, as sorted POSIX paths. Dependencies and hidden folders are skipped. */
export function markdownFiles(root, dir = '') {
  return readdirSync(path.join(root, dir)).sort().flatMap((name) => {
    if (name.startsWith('.') || name === 'node_modules' || name === 'episodes' || name === 'dist') return []
    const rel = path.posix.join(dir, name)
    if (statSync(path.join(root, rel)).isDirectory()) return markdownFiles(root, rel)
    return name.endsWith('.md') ? [rel] : []
  })
}

/** Name shared by the two languages of one document: `docs/evidence.fr.md` and `docs/evidence.en.md` give `docs/evidence`. */
export const keyOf = (file) => file.replace(/\.md$/, '').replace(/\.(fr|en)$/, '')

/**
 * Documents of the site: {key, section, files: {fr?, en?}, both}. `both` marks one file holding the two languages.
 * Throws when a published document matches no section, so that a new folder cannot vanish from the menu.
 */
export function collect(root) {
  const docs = new Map()
  for (const file of markdownFiles(root)) {
    if (LEFT_OUT.some((r) => r.test(file))) continue
    const section = SECTIONS.find((s) => s.match.test(file))
    if (!section) throw new Error(`no documentation section for ${file}`)
    const key = keyOf(file)
    const doc = docs.get(key) ?? { key, section: section.id, files: {}, both: BOTH.test(file) }
    const marked = /\.(fr|en)\.md$/.exec(file)?.[1]
    doc.files[marked ?? 'plain'] = file
    docs.set(key, doc)
  }
  for (const doc of docs.values()) {
    const { plain } = doc.files
    if (plain) {
      delete doc.files.plain
      // An unmarked file is the English one, except next to an English twin or in the folders written in French only.
      doc.files[!doc.both && (doc.files.en || FRENCH_ONLY.test(plain)) ? 'fr' : 'en'] = plain
    }
  }
  return [...docs.values()]
}

/** The file to show for a language: its own, else the other one. */
export const fileFor = (doc, lang) => doc.files[lang] ?? doc.files.fr ?? doc.files.en
/** Language the shown file is written in, or null when it holds both. */
export const languageOf = (doc, lang) => (doc.both ? null : doc.files[lang] ? lang : doc.files.fr ? 'fr' : 'en')

/**
 * Link rewriter for one document. Published documents stay on the site; other files go to GitHub.
 * A target that does not exist in the repository is recorded in `broken`.
 */
export function linker({ root, file, lang, up, byFile, broken }) {
  return (href) => {
    if (/^(https?:|mailto:|#)/.test(href)) return href
    const [target, hash] = href.split('#')
    const rel = path.posix.normalize(path.posix.join(path.posix.dirname(file), decodeURI(target)))
    const anchor = hash ? `#${hash}` : ''
    const doc = byFile.get(rel)
    if (doc) {
      // A link to the other language of a document changes language; a document in one language keeps the reader's.
      const to = doc.files.fr && doc.files.en ? (doc.files.fr === rel ? 'fr' : 'en') : lang
      return `${up}${to}/docs/${doc.key}/${anchor}`
    }
    if (rel.startsWith('..') || !existsSync(path.join(root, rel))) {
      broken.push(`${file}: ${href}`)
      return href
    }
    const kind = statSync(path.join(root, rel)).isDirectory() ? 'tree' : 'blob'
    return `${REPO}/${kind}/main/${rel.replace(/\/$/, '')}${anchor}`
  }
}

export const read = (root, file) => readFileSync(path.join(root, file), 'utf8')
