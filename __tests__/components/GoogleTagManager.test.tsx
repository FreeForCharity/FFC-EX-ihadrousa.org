import React from 'react'
import { renderToString } from 'react-dom/server'

// React suppresses <noscript> children in client-side renders (jsdom), so the
// markup is checked with a server-side renderToString.
async function noScriptHtml(gtmId?: string): Promise<string> {
  jest.resetModules()
  if (gtmId === undefined) jest.dontMock('../../src/lib/analytics.config')
  else jest.doMock('../../src/lib/analytics.config', () => ({ GTM_ID: gtmId }))
  const { GoogleTagManagerNoScript } = await import('../../src/components/google-tag-manager')
  return renderToString(<GoogleTagManagerNoScript />)
}

describe('GoogleTagManagerNoScript component', () => {
  it('renders a hidden, titled iframe for the configured container', async () => {
    const html = await noScriptHtml('GTM-TEST000')
    expect(html).toContain('<noscript>')
    expect(html).toContain('googletagmanager.com/ns.html?id=GTM-TEST000')
    expect(html).toContain('height="0"')
    expect(html).toContain('width="0"')
    expect(html).toContain('title="Google Tag Manager"')
  })

  it('renders nothing while the charity has no container of its own', async () => {
    expect(await noScriptHtml('')).toBe('')
  })

  it("never ships Free For Charity's container on this charity's site", async () => {
    expect(await noScriptHtml()).not.toContain('GTM-TQ5H8HPR')
  })
})
