# asyncio 詳細パターン集

SKILL.md本文で触れた基礎の先にある、実務でよく必要になるパターン。

## 並行数を制限する(タスクボム対策)

無制限に`TaskGroup`でタスクを作ると、大量のHTTPリクエストやDB接続で
リソースが枯渇する。`asyncio.Semaphore`でワーカープールを作る。

```python
import asyncio

async def fetch_with_limit(urls: list[str], max_concurrent: int = 10) -> list[str]:
    semaphore = asyncio.Semaphore(max_concurrent)

    async def _fetch(url: str) -> str:
        async with semaphore:
            async with asyncio.timeout(10):
                async with httpx.AsyncClient() as client:
                    resp = await client.get(url)
                    return resp.text

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(_fetch(u)) for u in urls]
    return [t.result() for t in tasks]
```

## タイムアウトとキャンセルの正しい扱い

```python
async def with_timeout_and_cleanup():
    resource = await acquire_resource()
    try:
        async with asyncio.timeout(5):
            await do_work(resource)
    except TimeoutError:
        logger.warning("work timed out")
        raise
    finally:
        await resource.release()  # キャンセルされても必ず実行される
```

`except Exception`で`CancelledError`まで捕捉しないこと。Python 3.11+では
`CancelledError`は`BaseException`を継承しているため、`except Exception`では
そもそも捕捉されないが、`except BaseException`を書くとキャンセル伝播が壊れる。

## 生産者/消費者パターン(asyncio.Queue)

```python
async def producer(queue: asyncio.Queue[str]) -> None:
    for item in items:
        await queue.put(item)
    await queue.put(None)  # 終了シグナル

async def consumer(queue: asyncio.Queue[str]) -> None:
    while (item := await queue.get()) is not None:
        await process(item)

async def main():
    queue: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
    async with asyncio.TaskGroup() as tg:
        tg.create_task(producer(queue))
        tg.create_task(consumer(queue))
```

## 同期コードとの境界

```python
# 同期ブロッキングI/Oはスレッドに逃がす
result = await asyncio.to_thread(blocking_function, arg1, arg2)

# CPUバウンドな処理はProcessPoolExecutorに逃がす(GILを回避)
loop = asyncio.get_running_loop()
result = await loop.run_in_executor(process_pool, cpu_heavy_function, data)
```

## fire-and-forgetタスクを安全に扱う

```python
# NG: 参照を保持しないと、ガベージコレクションで消え、例外も握りつぶされる
asyncio.create_task(background_job())

# OK: 参照を保持し、例外をログに残す
background_tasks: set[asyncio.Task] = set()

def spawn_background(coro):
    task = asyncio.create_task(coro)
    background_tasks.add(task)
    task.add_done_callback(background_tasks.discard)
    task.add_done_callback(lambda t: t.exception() and logger.error("background task failed", exc_info=t.exception()))
```
