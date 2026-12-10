# Profile tool plugin 模板

Host-only、无 UI、profile 级工具插件；所有会话都能调用，工具只读当前会话。

## 复制后改

- `package.json`：改 `name`、`description`；
- `cordis.patch.yml`：改插件 id / name；
- `index.mjs`：改工具 `name`、`description`、schema、execute；
- `locale/*.json`：改标题/描述；
- 图标省略，避免公共仓库引入二进制/SVG。

## 安装

用 `plugin_manager` 的 `install_bundle` 指向本目录；或界面 Plugins → Add plugin。

## 约束

- 不引入 `@deepseek-ai/dsh-tools`，直接注册 raw ToolDefinition，避免 profile 解析不到依赖；
- 工具只读当前会话事件，不写文件、不起后台任务；
- 需要跨会话共享状态时，另建服务，不要塞进这个模板。
