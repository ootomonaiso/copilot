// コンポーネント雛形: ロジックはカスタムフックに、表示は純粋コンポーネントに分離する

import { useQuery } from '@tanstack/react-query';

// --- ロジック: カスタムフック ---
function use{{Feature}}(id: string) {
  const { data, isPending, error } = useQuery({
    queryKey: ['{{feature}}', id],
    queryFn: () => fetch{{Feature}}(id),
  });
  return { {{feature}}: data, isPending, error };
}

// --- 表示: propsのみに依存した純粋コンポーネント ---
type {{Feature}}ViewProps = {
  {{feature}}: {{Feature}}Data | undefined;
  isPending: boolean;
  error: Error | null;
};

function {{Feature}}View({ {{feature}}, isPending, error }: {{Feature}}ViewProps) {
  if (isPending) return <Spinner />;
  if (error) return <ErrorMessage error={error} />;
  if (!{{feature}}) return null;

  return (
    <div>
      {/* {{feature}}を表示 */}
    </div>
  );
}

// --- 結合: コンテナ ---
type {{Feature}}Props = { id: string };

export function {{Feature}}({ id }: {{Feature}}Props) {
  const { {{feature}}, isPending, error } = use{{Feature}}(id);
  return <{{Feature}}View {{feature}}={ {{feature}} } isPending={isPending} error={error} />;
}
