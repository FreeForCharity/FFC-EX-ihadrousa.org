#!/usr/bin/env node
// Puts the "page not found" page in the site's own design: header, menu, search
// and footer from the copied pages. GitHub Pages serves out/404.html at any
// address, so a <base> tag makes every relative link start at the site root.
// Usage (after next build): node scripts/ffc-not-found.mjs out
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { isNextBuilt, wrapPolicyPage } from './ffc-wrap-policy-pages.mjs'

const outDir = process.argv[2] || 'out'
const base = `/${(process.env.NEXT_PUBLIC_BASE_PATH || '').replace(/^\/+|\/+$/g, '')}/`.replace(
  '//',
  '/'
)
for (const page of [join(outDir, '404.html'), join(outDir, '404', 'index.html')]) {
  if (!existsSync(page) || !isNextBuilt(readFileSync(page, 'utf8'))) continue
  const shell = readFileSync(join(outDir, 'index.html'), 'utf8')
  const wrapped = wrapPolicyPage(shell, readFileSync(page, 'utf8'), '', 0)
  if (!wrapped) throw new Error('ffc-not-found: the home page has no content area to use')
  writeFileSync(
    page,
    wrapped
      .replace(
        /<head\b[^>]*>/i,
        (tag) => `${tag}<base href="${base}"><meta name="robots" content="noindex">`
      )
      .replace(/\s(?:current-menu-item|current_page_item|current-menu-parent)\b/g, '')
  )
  console.log(`[ffc-not-found] ${page} is in the site design`)
}
