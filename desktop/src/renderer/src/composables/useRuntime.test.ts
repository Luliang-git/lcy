import { ref } from 'vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { useRuntime } from './useRuntime'
import type { BootstrapPayload, ChatSendPayload } from '../types'

class MockWebSocket {
  static instances: MockWebSocket[] = []
  static CONNECTING = 0
  static OPEN = 1
  static CLOSING = 2
  static CLOSED = 3

  readyState = MockWebSocket.OPEN
  sent: string[] = []
  private listeners = new Map<string, Array<(event?: any) => void>>()

  constructor(public readonly url: string) {
    MockWebSocket.instances.push(this)
  }

  addEventListener(type: string, listener: (event?: any) => void) {
    const bucket = this.listeners.get(type) || []
    bucket.push(listener)
    this.listeners.set(type, bucket)
  }

  send(payload: string) {
    this.sent.push(payload)
  }

  close() {
    this.readyState = MockWebSocket.CLOSED
    this.emit('close')
  }

  emit(type: string, event?: any) {
    for (const listener of this.listeners.get(type) || []) listener(event)
  }
}

function createBoot(): BootstrapPayload {
  return {
    app: 'LeCai AI',
    tools: [],
    skills: [],
    memory: {},
    modelConfig: {},
    control: { mode: 'ask_before_edit', pending: null },
    unarchivedHistory: [],
  }
}

function installWindow() {
  const storage = new Map<string, string>()
  vi.stubGlobal('window', {
    location: { protocol: 'http:', host: '127.0.0.1:5173' },
    lecai: undefined,
    localStorage: {
      getItem: (key: string) => storage.get(key) ?? null,
      setItem: (key: string, value: string) => { storage.set(key, value) },
      removeItem: (key: string) => { storage.delete(key) },
    },
    setTimeout,
    clearTimeout,
  })
}

describe('useRuntime busy guidance', () => {
  beforeEach(() => {
    MockWebSocket.instances = []
    installWindow()
    vi.stubGlobal('WebSocket', MockWebSocket as unknown as typeof WebSocket)
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
  })

  it('keeps normal send behavior when idle', () => {
    const boot = ref(createBoot())
    const runtime = useRuntime({
      boot,
      refreshMemory: vi.fn(async () => undefined),
      showToast: vi.fn(),
    })

    runtime.connectSocket()

    const sent = runtime.sendMessage('hello')

    expect(sent).toBe(true)
    expect(runtime.busy.value).toBe(true)
    expect(MockWebSocket.instances).toHaveLength(1)
    expect(JSON.parse(MockWebSocket.instances[0].sent[0])).toMatchObject({
      type: 'message',
      content: 'hello',
    })
  })

  it('stops the active turn and sends guidance in the same session', async () => {
    const boot = ref(createBoot())
    const showToast = vi.fn()
    vi.stubGlobal('fetch', vi.fn(async () => ({
      ok: true,
      json: async () => ({ cancelled: [{ id: 'turn:1' }] }),
    })))

    const runtime = useRuntime({
      boot,
      refreshMemory: vi.fn(async () => undefined),
      showToast,
    })

    runtime.connectSocket()
    runtime.sendMessage('first request')

    const payload: ChatSendPayload = {
      content: '改成只先分析，不要改代码',
      displayContent: '改成只先分析，不要改代码',
    }
    const sent = await runtime.submitBusyGuidance(payload)

    expect(sent).toBe(true)
    expect((fetch as any).mock.calls).toHaveLength(1)
    expect(MockWebSocket.instances[0].sent).toHaveLength(2)
    expect(JSON.parse(MockWebSocket.instances[0].sent[1])).toMatchObject({
      type: 'message',
      content: '改成只先分析，不要改代码',
      guidance: { kind: 'busy_continuation' },
    })
    const previousAssistant = runtime.messages.value.find((message) => message.role === 'assistant')
    expect(previousAssistant?.content).toContain('已根据新的引导继续')
  })

  it('does not send guidance when stop fails', async () => {
    const boot = ref(createBoot())
    vi.stubGlobal('fetch', vi.fn(async () => ({
      ok: false,
      json: async () => ({ error: '停止失败' }),
    })))

    const runtime = useRuntime({
      boot,
      refreshMemory: vi.fn(async () => undefined),
      showToast: vi.fn(),
    })

    runtime.connectSocket()
    runtime.sendMessage('first request')

    const sent = await runtime.submitBusyGuidance('继续，但先列风险')

    expect(sent).toBe(false)
    expect(MockWebSocket.instances[0].sent).toHaveLength(1)
    expect(runtime.busy.value).toBe(true)
  })

  it('blocks busy guidance while ask or plan is pending', async () => {
    const boot = ref(createBoot())
    boot.value.control = {
      mode: 'ask_before_edit',
      pending: { id: 'ask_1', kind: 'ask', status: 'waiting' },
    }
    const showToast = vi.fn()
    const runtime = useRuntime({
      boot,
      refreshMemory: vi.fn(async () => undefined),
      showToast,
    })

    runtime.connectSocket()
    runtime.sendMessage('first request')

    const sent = await runtime.submitBusyGuidance('补充一点上下文')

    expect(sent).toBe(false)
    expect(showToast).toHaveBeenCalledWith('当前有 Ask / Plan 正在等待处理，不能作为追加引导发送。')
    expect(MockWebSocket.instances[0].sent).toHaveLength(1)
  })
})
