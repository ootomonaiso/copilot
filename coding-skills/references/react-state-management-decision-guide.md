# 状態管理 判断ガイド

## 判断フローチャート

```
この状態はサーバーから取得したデータか?
├─ YES → TanStack Query(キャッシュ・再検証・ローディング状態を自動管理)
└─ NO → この状態はどれくらいの頻度で更新されるか?
    ├─ 低頻度(テーマ・認証情報・言語設定) → Context API
    └─ 高頻度・多数のコンポーネントが購読 → 外部状態管理ライブラリ
        ├─ まず試す既定の選択 → Zustand
        ├─ 更新の影響範囲を最小化したい(フォーム・派生グラフ) → Jotai
        └─ 大規模チーム・ミドルウェア/タイムトラベルDevTools必須 → Redux Toolkit
```

## Zustandのスライスパターン(10フィールド超のストアで推奨)

```js
const createUserSlice = (set, get) => ({
  user: null,
  setUser: (user) => set({ user }),
});
const createCartSlice = (set, get) => ({
  items: [],
  addItem: (item) => set((s) => ({ items: [...s.items, item] })),
});

const useStore = create((...a) => ({
  ...createUserSlice(...a),
  ...createCartSlice(...a),
}));

// セレクタで再レンダー最小化(storeの一部だけ購読する)
const items = useStore((s) => s.items);
```

## パフォーマンスの実測差(参考値)

1000コンポーネントへの単一値Context更新で全体再レンダー約42msに対し、
Zustand/Jotaiは該当1コンポーネントのみ約1.5〜1.8msで済む例が報告されている。
Contextを頻繁更新の状態に使うと、この再レンダーコストが蓄積する。

## よくある誤り

- **Context 1つに全ての状態を詰め込む**: 1つでも値が変わるとContextの
  全消費者が再レンダーされる。関心事ごとにContextを分割する
- **TanStack Queryで取得したデータをさらにZustandにコピーする**: サーバー
  データとクライアント状態の境界が崩れ、再検証(invalidation)が二重管理に
  なる。サーバーデータはTanStack Queryのキャッシュのみに置く
- **Reduxのボイラープレートを嫌って全部useState+propsドリリングにする**:
  3階層以上のprops drillingが発生したら、Context化か外部ストアへの移行を検討する
