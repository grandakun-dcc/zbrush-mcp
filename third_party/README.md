# third_party

`dcc_mcp_zbrush_socket_bridge.py` 与 `init.py` 不是本项目原创，它们来自
[dcc-mcp/dcc-mcp-zbrush](https://github.com/dcc-mcp/dcc-mcp-zbrush)（MIT License），
是安装到 ZBrush Python 目录后、在 ZBrush 内部开 127.0.0.1:9877 JSON-RPC 端口的那个插件。

放在这里的目的：
1. 让人知道 server.py 依赖的 16 个桥方法从哪来、怎么实现；
2. 离线安装时可以照抄到 `%APPDATA%\Maxon\Maxon ZBrush <version>\Python\`。

自 v0.2.0 起，随库桥脚本将默认端口从上游的 `9876` 改为 `9877`，避免与 Blender 冲突。更新上游快照时保留此差异并运行端口测试。`init.py` 是启动辅助文件，已有启动脚本时仅合并一次导入段。详见 [来源说明](../THIRD_PARTY_NOTICES.md)。
