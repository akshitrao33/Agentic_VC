import type { SSEEvent } from "./types";

type EventHandler = (event: SSEEvent) => void;
type ErrorHandler = (error: Event) => void;

export class BoardroomSSE {
  private es: EventSource | null = null;
  private handlers: Map<string, EventHandler[]> = new Map();
  private onErrorFn: ErrorHandler | null = null;
  private reconnectAttempts = 0;
  private maxReconnects = 3;

  constructor(private url: string) {}

  on(eventType: string, handler: EventHandler): this {
    const existing = this.handlers.get(eventType) ?? [];
    this.handlers.set(eventType, [...existing, handler]);
    return this;
  }

  onError(handler: ErrorHandler): this {
    this.onErrorFn = handler;
    return this;
  }

  connect(): this {
    this.es = new EventSource(this.url);

    this.es.onmessage = (raw: MessageEvent) => {
      try {
        const event: SSEEvent = JSON.parse(raw.data);
        const handlers = this.handlers.get(event.type) ?? [];
        const wildcardHandlers = this.handlers.get("*") ?? [];
        [...handlers, ...wildcardHandlers].forEach((h) => h(event));
      } catch {
        // malformed JSON — ignore
      }
    };

    this.es.onerror = (err) => {
      if (this.onErrorFn) this.onErrorFn(err);
      if (this.reconnectAttempts < this.maxReconnects) {
        this.reconnectAttempts++;
        setTimeout(() => this.connect(), 2000 * this.reconnectAttempts);
      }
    };

    return this;
  }

  disconnect(): void {
    this.es?.close();
    this.es = null;
  }
}

export function createBoardroomSSE(streamUrl: string): BoardroomSSE {
  return new BoardroomSSE(streamUrl);
}
