---
name: react-coding-standards
description: >-
  モダンなReact(19系、Server Components/Actions/Compiler)のベストプラクティスを適用するSkill。Hooksの適切な使い分け(useEffectの誤用回避)、コンポーネント設計(カスタムフックへのロジック分離)、状態管理ライブラリの選定(Context/Zustand/Jotai/Redux Toolkit)、TypeScript統合、React Testing Libraryでのテストを扱う。
  「Reactで実装して」「このコンポーネントをレビューして」「状態管理はどうすべきか」「useEffectの使い方を直して」「Reactのテストを書いて」のような依頼があれば必ず使うこと。.jsx/.tsxファイルを新規作成・編集する場面では明示的に頼まれていなくても適用する。
license: Unlicensed
---

# React コーディング Skill

モダンなReact(19系以降)のコーディング規約・設計パターンを適用する。

## Core Principles

1. **まずReact Compiler/Server Components/Actionsに任せる**: 手動最適化(`useMemo`/`useCallback`)やデータフェッチの`useEffect`は、まず標準機能で解決できないか検討する。
2. **useEffectはエスケープハッチ**: 既定の道具にしない。派生状態はレンダー中に直接計算し、データフェッチはServer Components/ライブラリに委譲する。
3. **ロジックはカスタムフックに、表示は純粋コンポーネントに分離する**。
4. **状態の種類に応じてツールを選ぶ**: サーバーデータ・クライアント状態・低頻度グローバル設定を混同しない。
5. **振る舞いをテストする**: 実装詳細ではなく、ユーザーが見る結果をテストする。

## 1) 書く前に確認すること

- 対象のReactバージョン(既定: 19系。Server Components/Actionsが使える環境か)
- TypeScriptを使うか
- 状態の種類: サーバーデータか、頻繁に更新されるクライアント状態か、低頻度のグローバル設定か

## 2) 必須の基礎

### フォーム・非同期処理はActions APIを使う

```jsx
const [error, submitAction, isPending] = useActionState(
  async (previousState, formData) => {
    const error = await updateName(formData.get("name"));
    return error ?? null;
  },
  null,
);

function SubmitButton() {
  const { pending } = useFormStatus(); // 親<form>の送信状態を子から読む
  return <button disabled={pending}>{pending ? "Submitting..." : "Submit"}</button>;
}
```

`use()`フックでPromiseやコンテキストを読み取る(Suspenseと連携):

```jsx
function Person({ personPromise }) {
  const person = use(personPromise);
  return <div>{person.name}</div>;
}
```

### Hooksのルール

- トップレベルでのみ呼ぶ(ループ・条件分岐・ネスト関数内では不可)
- `useEffect`の誤用を避ける: (1)派生状態の計算、(2)データフェッチ、(3)イベント応答ロジックは`useEffect`に書かない。1つのeffectは1つの関心事に絞り、サブスクリプション/タイマーには必ずクリーンアップ関数を返す
- `react-hooks/exhaustive-deps` ESLintルールを有効にする
- `useMemo`/`useCallback`はプロファイリングで必要性が実証されない限り追加しない(React Compilerが大半を自動化する)

### カスタムフックの設計

「同じ`useState`/`useEffect`の組み合わせを2回書いたら、それはフックになりたがっている」。命名は必ず`use`接頭辞で、ドメイン指向に(`useForm`, `useAuth`, `useDebouncedValue`)。1フック1外部関心事に留める。

### コンポーネント設計: ロジックはフックに、表示は純粋に

```jsx
// ロジック: カスタムフック
function useUserProfile(userId) {
  const { data, isPending } = useQuery(['user', userId], () => fetchUser(userId));
  return { user: data, isPending };
}

// 表示: propsのみに依存した純粋コンポーネント
function UserProfileView({ user, isPending }) {
  if (isPending) return <Spinner />;
  return <div>{user.name}</div>;
}

function UserProfile({ userId }) {
  const { user, isPending } = useUserProfile(userId);
  return <UserProfileView user={user} isPending={isPending} />;
}
```

この分離により、表示コンポーネントはモックpropsで単体テストでき、ロジックはフック単体でテストできる。

### 状態管理: 種類で選ぶ

| 状態の種類 | 推奨ツール |
| - | - |
| サーバーデータ(API) | TanStack Query(クライアント状態と明確に分離) |
| 低頻度グローバル設定(テーマ・認証・言語) | Context API |
| 頻繁に更新されるクライアント状態(既定の選択) | Zustand(~1.2KB、プロバイダー不要) |
| 更新の影響範囲を最小化したい(フォーム・派生グラフ) | Jotai(atomベース) |
| 大規模チーム・ミドルウェア/DevTools重視 | Redux Toolkit |

Context APIは値が変わるとすべての消費者が再レンダーされるため、頻繁に更新される状態には使わない。

```js
// Zustand: セレクタで再レンダー最小化
const items = useStore((s) => s.items);
```

## 3) TypeScript統合(該当する場合)

```tsx
// React.FCは使わずplainなinterface/typeでpropsをモデル化する
type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant: 'primary' | 'secondary';
};

// 相互排他的なpropsは判別可能なユニオン型でモデル化する
type AlertProps =
  | { status: 'success'; message: string }
  | { status: 'error'; message: string; retry: () => void };
```

`any`は使わず、不確実な型には`unknown`でnarrowingする。ジェネリクスは2つ目の似たコンポーネントが出てから導入する(早すぎる汎用化を避ける)。

## 4) パフォーマンス最適化(正しさを確認した後)

```jsx
// ルートレベルのコード分割(初期バンドル削減、LCP改善)
const Dashboard = React.lazy(() => import('./Dashboard'));

function App() {
  return (
    <Suspense fallback={<Spinner />}>
      <Dashboard />
    </Suspense>
  );
}
```

React Compilerを有効化し、残存するボトルネックのみプロファイラで特定してから手動最適化する。軽量な計算のメモ化はオーバーヘッドの方が大きくなることがある。

## 5) テスト(React Testing Library)

振る舞いをテストする。アクセシビリティ優先のクエリ(`getByRole`, `getByLabelText`)を`getByTestId`より優先する。

```jsx
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

test('submits the form', async () => {
  const user = userEvent.setup();
  render(<LoginForm />);

  await user.type(screen.getByLabelText(/email/i), 'a@b.com');
  await user.click(screen.getByRole('button', { name: /submit/i }));

  expect(await screen.findByText(/success/i)).toBeInTheDocument();
});
```

カスタムフックは`renderHook`で単体テスト可能だが、本来はフックを使うコンポーネント経由でテストし、ユーザーが見る結果に基づくアサーションを優先する。

## 6) 参考資料・テンプレート

- [`references/state-management-decision-guide.md`](references/state-management-decision-guide.md) — 状態管理ツール選定フローチャートとパフォーマンス実測値
- [`references/testing-patterns.md`](references/testing-patterns.md) — 非同期UI・MSW・クエリ優先順位の詳細
- [`assets/templates/component.tsx`](assets/templates/component.tsx) — ロジック(フック)/表示(純粋コンポーネント)分離の雛形
- [`assets/templates/custom-hook.ts`](assets/templates/custom-hook.ts) — カスタムフックの雛形

## 7) 最終セルフチェック

- [ ] `useEffect`を派生状態の計算・データフェッチ・イベント応答ロジックに使っていないか
- [ ] `useMemo`/`useCallback`/`memo`をプロファイリングの根拠なく追加していないか
- [ ] ロジックはカスタムフックに、表示は純粋コンポーネントに分離されているか
- [ ] 状態の種類(サーバー/クライアント/低頻度グローバル)に応じて適切なツールを選んでいるか
- [ ] テストは実装詳細でなく振る舞いを検証しているか(`getByRole`/`getByLabelText`優先)
- [ ] TypeScript使用時、`any`がなく判別可能なユニオン型で相互排他的な状態を表現しているか
