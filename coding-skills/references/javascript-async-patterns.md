# 非同期処理 詳細パターン集

## デバウンス・スロットル(AbortControllerと組み合わせる)

```js
function debounceAsync(fn, delayMs) {
  let timer;
  let controller;

  return (...args) => {
    clearTimeout(timer);
    controller?.abort();
    controller = new AbortController();

    return new Promise((resolve, reject) => {
      timer = setTimeout(async () => {
        try {
          resolve(await fn(...args, { signal: controller.signal }));
        } catch (e) {
          reject(e);
        }
      }, delayMs);
    });
  };
}

const search = debounceAsync((query, { signal }) =>
  fetch(`/api/search?q=${query}`, { signal }).then(r => r.json()), 300);
```

## リトライ(指数バックオフ)

```js
async function withRetry(fn, { maxAttempts = 3, baseDelayMs = 200 } = {}) {
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      return await fn();
    } catch (error) {
      if (attempt === maxAttempts) throw error;
      const delay = baseDelayMs * 2 ** (attempt - 1);
      await new Promise(r => setTimeout(r, delay));
    }
  }
}
```

一時的な障害(ネットワーク断・5xxエラー)にのみリトライする。4xxエラー
(クライアント側の誤り)は即座に失敗させる。

## イベントエミッタパターン(軽量な状態通知)

```js
class EventBus extends EventTarget {
  emit(type, detail) {
    this.dispatchEvent(new CustomEvent(type, { detail }));
  }
}

const bus = new EventBus();
bus.addEventListener('userUpdated', (e) => console.log(e.detail));
bus.emit('userUpdated', { id: 1, name: 'Alice' });
```

`EventTarget`は標準APIであり、独自のPub/Sub実装やライブラリへの依存を
避けられる。

## 並行処理の落とし穴チェックリスト

- [ ] ループ内`await`を書いていないか(並列可能なら`Promise.allSettled`)
- [ ] `create_task`/`setTimeout`等の結果を誰も待っていない(fire-and-forget)
      箇所で、エラーが握りつぶされていないか
- [ ] タイムアウトを設定しているか(無限に待ち続ける呼び出しがないか)
- [ ] `AbortController`でクリーンアップ可能になっているか(コンポーネントの
      アンマウント・ページ遷移時にリクエストを中断できるか)
