export type AiState = 'idle' | 'thinking' | 'working' | 'waiting' | 'stopped' | 'success' | 'error';
export interface AiStatus {
  listening: boolean;
  error: string | null;
  snapshot: { state: AiState; activeSessions: number };
}
export const aiLabels: Record<AiState, string> = {
  idle: '', thinking: 'Codex 正在思考', working: 'Codex 正在使用工具',
  waiting: 'Codex 等待你的授权', stopped: 'Codex 已停止响应',
  success: '任务已完成', error: 'AI 执行遇到异常',
};
export function isAiTyping(state: AiState): boolean {
  return state === 'thinking' || state === 'working';
}
