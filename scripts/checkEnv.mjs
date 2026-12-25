import fs from 'node:fs'

function loadEnvFile(path) {
  if (!fs.existsSync(path)) return

  for (const line of fs.readFileSync(path, 'utf8').split(/\r?\n/)) {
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

const required = [
  'NEXT_PUBLIC_SUPABASE_URL',
  'NEXT_PUBLIC_SUPABASE_ANON_KEY',
]

const cardAssets = 'NEXT_PUBLIC_CARD_ASSETS_HOST'
const missing = required.filter(name => !process.env[name]?.trim())

if (missing.length > 0) {
  console.error(`Missing required environment variables: ${missing.join(', ')}`)
  process.exit(1)
}

if (!process.env[cardAssets]?.trim()) {
  console.warn(`Warning: ${cardAssets} is not set. Card image paths may not resolve.`)
}

const supabaseUrl = process.env.SUPABASE_URL?.trim()
const serviceRoleKey = process.env.SUPABASE_SERVICE_ROLE_KEY?.trim()
if (!supabaseUrl || !serviceRoleKey) {
  console.log('Info: card import credentials are not configured.')
} else {
  console.log('Info: card import credentials are configured.')
}

console.log('Environment check passed.')
