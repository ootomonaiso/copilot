// カスタムフック雛形: 1フック1外部関心事、呼び出し元が必要なものだけ返す

import { useState, useEffect, useCallback } from 'react';

type Use{{Name}}Options = {
  // {{オプション}}
};

type Use{{Name}}Return = {
  // {{返り値}}
};

export function use{{Name}}(options: Use{{Name}}Options): Use{{Name}}Return {
  const [state, setState] = useState(/* 初期値 */);

  useEffect(() => {
    // サブスクリプション・タイマー等の副作用。クリーンアップを必ず返す
    const subscription = subscribeToSomething((value) => setState(value));
    return () => subscription.unsubscribe();
  }, [/* 依存配列 */]);

  const action = useCallback(() => {
    // 呼び出し元に提供するアクション
  }, [/* 依存配列 */]);

  return {
    // 必要なものだけを返す。内部実装の詳細(setState自体など)は返さない
  };
}
