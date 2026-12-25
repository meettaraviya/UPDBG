import fsSync from 'node:fs'
import fs from 'node:fs/promises'
import path from 'node:path'

function loadEnvFile(filePath) {
  if (!fsSync.existsSync(filePath)) return

  for (const line of fsSync.readFileSync(filePath, 'utf8').split(/\r?\n/)) {
    const trimmed = line.trim()
    if (!trimmed || trimmed.startsWith('#')) continue

    const match = trimmed.match(/^([A-Za-z_][A-Za-z0-9_]*)=(.*)$/)
    if (!match) continue

    const [, name, rawValue] = match
    if (process.env[name] !== undefined) continue

    let value = rawValue.trim()
    if (
      (value.startsWith('"') && value.endsWith('"')) ||
      (value.startsWith("'") && value.endsWith("'"))
    ) {
      value = value.slice(1, -1)
    }
    process.env[name] = value
  }
}

loadEnvFile('.env.local')
loadEnvFile('.env')

const supabaseUrl = (
  process.env.SUPABASE_URL || process.env.NEXT_PUBLIC_SUPABASE_URL || ''
).replace(/\/+$/, '')
const apiKey =
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || process.env.SUPABASE_SERVICE_ROLE_KEY

if (!supabaseUrl || !apiKey) {
  console.error(
    'Missing Supabase credentials. Set SUPABASE_URL (or NEXT_PUBLIC_SUPABASE_URL) and NEXT_PUBLIC_SUPABASE_ANON_KEY (or SUPABASE_SERVICE_ROLE_KEY).'
  )
  process.exit(1)
}

const PAGE_SIZE = 1000
const OUTPUT_DIR = process.argv[2] || path.join('data', 'exports')

function csvCell(value) {
  const text =
    value == null
      ? ''
      : typeof value === 'object'
        ? JSON.stringify(value)
        : String(value)

  return `"${text.replace(/"/g, '""')}"`
}

async function fetchAllCards() {
  const cards = []

  for (let offset = 0; ; offset += PAGE_SIZE) {
    const url = new URL(`${supabaseUrl}/rest/v1/cards_flat`)
    url.search = new URLSearchParams({
      select: '*',
      order: 'card_id.asc',
      limit: String(PAGE_SIZE),
      offset: String(offset),
    }).toString()

    const response = await fetch(url, {
      headers: {
        apikey: apiKey,
        Authorization: `Bearer ${apiKey}`,
      },
    })

    if (!response.ok) {
      const responseText = await response.text()
      throw new Error(`Supabase cards_flat request failed (${response.status}): ${responseText}`)
    }

    const page = await response.json()
    if (!Array.isArray(page)) {
      throw new Error('Supabase cards_flat returned an unexpected response shape.')
    }

    cards.push(...page)
    console.log(`Fetched ${cards.length} cards...`)

    if (page.length < PAGE_SIZE) break
  }

  return cards
}

async function main() {
  const cards = await fetchAllCards()
  if (cards.length === 0) {
    throw new Error('No card records found in the cards_flat view.')
  }

  const fields = [...new Set(cards.flatMap(card => Object.keys(card)))]

  await fs.mkdir(OUTPUT_DIR, { recursive: true })

  const json = {
    source: 'Supabase cards_flat',
    exported_at: new Date().toISOString(),
    count: cards.length,
    cards,
  }

  const csv = [
    fields.map(csvCell).join(','),
    ...cards.map(card => fields.map(field => csvCell(card[field])).join(',')),
  ].join('\r\n')

  await Promise.all([
    fs.writeFile(path.join(OUTPUT_DIR, 'cards.json'), `${JSON.stringify(json, null, 2)}\n`),
    fs.writeFile(path.join(OUTPUT_DIR, 'cards.csv'), `${csv}\r\n`),
  ])

  console.log(`Exported ${cards.length} cards to ${OUTPUT_DIR}`)
}

main().catch(error => {
  console.error('Card export failed:', error)
  process.exitCode = 1
})
