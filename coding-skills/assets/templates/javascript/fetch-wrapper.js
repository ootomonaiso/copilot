// fetchラッパー雛形: タイムアウト・エラーハンドリング・AbortControllerを統合

export class HttpError extends Error {
  constructor(message, status, body) {
    super(message);
    this.name = 'HttpError';
    this.status = status;
    this.body = body;
  }
}

/**
 * @param {string} url
 * @param {RequestInit & { timeoutMs?: number }} [options]
 */
export async function fetchJson(url, { timeoutMs = 10000, ...init } = {}) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(url, { ...init, signal: controller.signal });

    if (!response.ok) {
      const body = await response.text().catch(() => null);
      throw new HttpError(`HTTP ${response.status}`, response.status, body);
    }

    return await response.json();
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new HttpError('Request timed out', 0, null);
    }
    throw error;
  } finally {
    clearTimeout(timeout);
  }
}

// 使用例:
// const data = await fetchJson('/api/users/1', { timeoutMs: 5000 });
