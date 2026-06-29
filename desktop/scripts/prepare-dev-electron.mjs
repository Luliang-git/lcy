import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const root = path.resolve(__dirname, '..')
const infoPlistPath = path.join(root, 'node_modules', 'electron', 'dist', 'Electron.app', 'Contents', 'Info.plist')
const desiredName = '乐采AI智能体'

function replacePlistValue(source, key, value) {
  const pattern = new RegExp(`(<key>${key}</key>\\s*<string>)([^<]*)(</string>)`)
  return source.replace(pattern, `$1${value}$3`)
}

if (!fs.existsSync(infoPlistPath)) {
  console.warn(`[prepare-dev-electron] skipped: ${infoPlistPath} not found`)
  process.exit(0)
}

const original = fs.readFileSync(infoPlistPath, 'utf8')
let next = original
next = replacePlistValue(next, 'CFBundleDisplayName', desiredName)
next = replacePlistValue(next, 'CFBundleName', desiredName)

if (next !== original) {
  fs.writeFileSync(infoPlistPath, next, 'utf8')
  console.log(`[prepare-dev-electron] updated Electron.app name -> ${desiredName}`)
} else {
  console.log(`[prepare-dev-electron] Electron.app name already set -> ${desiredName}`)
}
