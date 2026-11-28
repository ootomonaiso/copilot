# Python・Raspberry Pi

- `pyproject.toml`、ロック、requirements、systemd、配備スクリプトからPythonと依存版を特定する。
- `logging.getLogger(__name__)` を使い、`basicConfig` はエントリーポイントだけで行う。
- GPIO、I2C、SPI、NFC、シリアル、カメラをアダプターの背後へ置く。
- 実機とモックは同じProtocol/ABC契約を満たし、モック成功を実機成功としない。
- GPIO出力は例外時も安全状態へ戻す。通電時間、再入防止、極性、番号方式を明記する。
- systemdのUser、WorkingDirectory、EnvironmentFile、Restart、ログ、権限を定義し、根拠なくroot実行しない。
- Windowsモック、Pi実機、周辺機器、Chromiumキオスクを別段階で検証する。
