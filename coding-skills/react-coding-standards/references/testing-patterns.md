# React Testing Library 詳細パターン集

## 非同期UIのテスト

```jsx
test('ロード完了後にデータが表示される', async () => {
  render(<UserProfile userId="1" />);

  // ローディング中の表示を確認
  expect(screen.getByRole('status')).toBeInTheDocument();

  // findByはPromiseを返し、要素が現れるまで待つ
  expect(await screen.findByText(/Alice/)).toBeInTheDocument();
});
```

## カスタムフックのテスト(補助的に使う)

```jsx
import { renderHook, act } from '@testing-library/react';

test('increments counter', () => {
  const { result } = renderHook(() => useCounter(10));
  expect(result.current.count).toBe(10);

  act(() => {
    result.current.increment();
  });
  expect(result.current.count).toBe(11);
});
```

本来はフックを使うコンポーネント経由でテストし、ユーザーが見る結果を
反映したアサーションにすべき。孤立したフック単体テストは、フックのロジックが
複雑でコンポーネント経由だと検証しにくい場合の補助として使う。

## 外部APIのモック(MSW推奨)

```js
import { http, HttpResponse } from 'msw';
import { setupServer } from 'msw/node';

const server = setupServer(
  http.get('/api/users/:id', ({ params }) => {
    return HttpResponse.json({ id: params.id, name: 'Alice' });
  }),
);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

MSWはネットワークレイヤーでインターセプトするため、`fetch`/`axios`どちらを
使っていても同じモック定義で動作し、実装の詳細に依存しない。

## クエリの優先順位(避けるべきものから推奨まで)

1. `getByTestId` — 最後の手段。他に方法がない場合のみ
2. `getByText` — 表示テキストで検索。ボタン等のinteractiveな要素には不向き
3. `getByLabelText` — フォーム要素に最適
4. `getByRole` — 最優先。アクセシビリティツリーに基づくため、支援技術が
   到達できないマークアップはテストも失敗する(アクセシビリティとテストの
   質を同時に担保する)

```jsx
screen.getByRole('button', { name: /submit/i });
screen.getByRole('textbox', { name: /email/i });
```

## よくある失敗

- `fireEvent`ではなく`userEvent`を使う(より実際のユーザー操作に近い。
  `await user.click()`等、常に`await`する)
- `act()`警告が出た場合、それは「状態更新がReactの管理外で起きている」
  サイン。多くは`await`漏れが原因
- スナップショットテスト(`toMatchSnapshot`)は実装詳細に強く依存するため、
  UIの構造テストには使わず、意図が明確なアサーションを書く
