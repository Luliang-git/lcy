import { describe, it, expect } from 'vitest'
import { buildBackendCommand } from './backend-command'

const config = { root: '/repo', host: '127.0.0.1', port: 8765 }
const tailArgs = ['web', '--host', '127.0.0.1', '--port', '8765', '--no-open']

describe('buildBackendCommand', () => {
  it('uses the venv le-ai-agent binary when present', () => {
    const fileExists = (p: string) => p === '/repo/.venv/bin/le-ai-agent'
    const { command, args } = buildBackendCommand({ config, env: {}, fileExists })
    expect(command).toBe('/repo/.venv/bin/le-ai-agent')
    expect(args).toEqual(tailArgs)
  })

  it('falls back to PATH le-ai-agent when no venv binary exists', () => {
    const { command, args } = buildBackendCommand({ config, env: {}, fileExists: () => false })
    expect(command).toBe('le-ai-agent')
    expect(args).toEqual(tailArgs)
  })

  it('lets LECAI_BACKEND_CMD override and prepend its base args', () => {
    const { command, args } = buildBackendCommand({
      config,
      env: { LECAI_BACKEND_CMD: 'python -m agent.webui' },
      fileExists: () => true,
    })
    expect(command).toBe('python')
    expect(args).toEqual(['-m', 'agent.webui', ...tailArgs])
  })

  it('uses the bundled backend when packaged resources provide it', () => {
    const bundled = '/Applications/LeCai AI.app/Contents/Resources/backend/le-ai-agent'
    const { command, args } = buildBackendCommand({
      config,
      env: {},
      bundledBackendPath: bundled,
      fileExists: (p) => p === bundled,
    })

    expect(command).toBe(bundled)
    expect(args).toEqual(tailArgs)
  })

  it('keeps explicit backend override ahead of the bundled backend', () => {
    const { command, args } = buildBackendCommand({
      config,
      env: { LECAI_BACKEND_CMD: 'python -m agent.webui' },
      bundledBackendPath: '/bundle/backend/le-ai-agent',
      fileExists: () => true,
    })

    expect(command).toBe('python')
    expect(args).toEqual(['-m', 'agent.webui', ...tailArgs])
  })

  it('ignores a blank LECAI_BACKEND_CMD', () => {
    const { command } = buildBackendCommand({
      config,
      env: { LECAI_BACKEND_CMD: '   ' },
      fileExists: () => false,
    })
    expect(command).toBe('le-ai-agent')
  })
})
