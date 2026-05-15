// PenguinBot V3 — Zustand State Store
import { create } from 'zustand';
import type { TelemetryPacket } from '../services/bleService';

interface BotState {
  telemetry: TelemetryPacket | null;
  connected: boolean;
  deviceName: string | null;
  chatMessages: Array<{ role: 'user' | 'assistant' | 'system'; text: string }>;
  expressions: string[];

  setTelemetry: (t: TelemetryPacket) => void;
  setConnected: (v: boolean, name?: string) => void;
  addChatMessage: (role: 'user' | 'assistant' | 'system', text: string) => void;
  clearChat: () => void;
}

export const useBotStore = create<BotState>((set) => ({
  telemetry: null,
  connected: false,
  deviceName: null,
  chatMessages: [
    { role: 'system', text: 'PenguinBot V3 已上线！' },
  ],
  expressions: [
    'neutral', 'happy', 'sad', 'angry', 'surprised',
    'wink', 'love', 'sleep', 'confused', 'excited',
  ],

  setTelemetry: (t) => set({ telemetry: t }),
  setConnected: (v, name) => set({ connected: v, deviceName: name ?? null }),
  addChatMessage: (role, text) =>
    set((s) => ({ chatMessages: [...s.chatMessages, { role, text }] })),
  clearChat: () =>
    set({ chatMessages: [{ role: 'system', text: '对话已清空~' }] }),
}));
