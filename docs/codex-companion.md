# Phase A：Codex 桌宠联动原型

本功能通过本机事件控制爪子、键帽、喝茶和摸鱼动画，不发送真实键盘输入，不调用模型 API。
默认关闭；设置 → AI 伴侣 → 联动 Codex。关闭后立即停止监听、清空会话并恢复键鼠跟随。
仅支持 **Codex 的本地执行环境**；不假设普通 ChatGPT 聊天或云端任务会调用本机脚本。

## 使用 Release 配置包

从 [v0.2.0 Release](https://github.com/MercuryHC/YIERBUBU/releases/tag/v0.2.0) 下载 macOS 通用 DMG 与 Codex 配置 ZIP。退出旧桌宠、安装到“应用程序”，解压配置包后运行 `python3 install_macos.py`。脚本保留已有密钥和其他 Hooks，备份后合并配置；随后在 Codex 中审阅信任脚本，再重启桌宠并开启联动。详见包内 README。以下手动方式供源码开发与自定义部署使用。

## 快速运行（macOS）

需要 Node.js 22+、Python 3.9+、Rust stable 和 Xcode Command Line Tools。

```sh
npm ci
# 在运行桌宠和 Codex 的两个终端中使用同一个随机 token。
export YIERBUBU_AI_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export YIERBUBU_AI_PORT=47831
npm run tauri:dev
```

保留以上终端的环境，在另一个终端设置相同 token 后启动 `codex`。
不要把 token 放进仓库、hook 命令参数或 PR；不要把随机生成命令分别运行两次（会得到不同值）。
`YIERBUBU_AI_PORT` 可省略，默认 47831，范围 1024–65535。token 长度须为 32–256 字符。
从 Finder/Dock 或开机自启动启动的应用通常不继承终端变量；可从配置好环境的终端测试，或使用下文的 macOS 私有配置文件。
仅开启 AI 联动无需授予 macOS 全局输入监控权限；原有键鼠同步仍按自己的权限设置运行。

生成配置片段：

```sh
python3 integrations/codex/configure_hooks.py > hooks.generated.json
```

脚本输出当前 Python 与 `pet_hook.py` 的绝对路径。将片段中的 `hooks` 条目**合并**到
`~/.codex/hooks.json`（或 `CODEX_HOME/hooks.json`、受信任项目的 `.codex/hooks.json`），
保留已有条目。生成文件本身不会自动安装；不要在多个层重复配置同一套 hooks。
在 CLI `/hooks` 或桌面 Settings → Hooks 中审阅并信任配置，然后重新开始一次本地任务。
更新脚本或路径后重新生成和审阅。没有修改你现有的 Codex 配置或授权策略。

Windows：使用 Python 3 的 `python` 或 `py -3` 运行生成器，复制输出至
`%USERPROFILE%\.codex\hooks.json`；在同一 PowerShell 环境设置
`$env:YIERBUBU_AI_TOKEN`、可选的 `$env:YIERBUBU_AI_PORT` 后启动桌宠和 Codex。
生成器使用当前解释器和脚本的绝对路径，支持路径中的空格。Rust 接收端使用跨平台标准库 UDP。

## 手动验收

开启联动后在配置好同一 token 的终端依次运行；每条之间观察桌宠：

```sh
python3 integrations/codex/pet_hook.py --demo thinking --turn demo-1
python3 integrations/codex/pet_hook.py --demo working --turn demo-1
python3 integrations/codex/pet_hook.py --demo waiting --turn demo-1
python3 integrations/codex/pet_hook.py --demo stopped --turn demo-1
# 成功与失败是协议测试事件，并不伪装成 Hooks 能确认的任务结果。
python3 integrations/codex/pet_hook.py --demo thinking --turn demo-2
python3 integrations/codex/pet_hook.py --demo success --turn demo-2
python3 integrations/codex/pet_hook.py --demo thinking --turn demo-3
python3 integrations/codex/pet_hook.py --demo error --turn demo-3
```

- thinking/working：不操作键盘也会模拟打字；thinking 随机字母投影（需开启投影），working 更快。不会产生真实按键或自动持续冒汗。
- waiting：喝茶并提示等待授权。联动脚本不批准、不拒绝任何工具操作。
- stopped/success：进入原有摸鱼动画并隐藏额外状态文字；后端终态 4 秒后退回 idle，摸鱼仍可持续到唤醒。error：摇头与异常提示，4 秒后退回 idle。
- 关闭联动：提示消失，原按键投影、键鼠跟随、揉头、角色切换仍可用。
- 开启系统“减少动态效果”：显示静态工作姿势与文字，不持续循环动画。
- 暂停/隐藏桌宠：停止 AI 动画刷新；恢复后读取最新快照。
- 两个不同 `--session` 同时工作：一个停止不会覆盖另一个；等待授权优先显示。
- 验证真正的 Codex 流程：提交一个包含工具执行的本地任务，观察思考、工具、授权和停止。
  `--demo` 只验证桥接与动画，不等于已验证 Codex 实际触发了 hook。

## 事件对应与已知边界

核对日期：2026-12-05；本机 `codex-cli 0.169.0`，`codex features list` 显示 hooks 已启用。
官方 [Hooks 文档](https://learn.chatgpt.com/docs/hooks) 是安装与事件语义依据。

| 输入 | 状态 | 表现 |
| --- | --- | --- |
| UserPromptSubmit、PreModelRequest、PostToolUse | thinking | 敲键盘 |
| PreToolUse | working | 更快敲键盘 |
| PermissionRequest | waiting | 喝茶并提示授权 |
| Stop | stopped | 原有“摸鱼中”动画，不是成功断言 |
| Interrupt | idle | 立即恢复待机 |
| PostModelRequest，status=failed | error | “AI 执行遇到异常”；重试可恢复 |

Hooks 不提供可靠的全局任务结果或授权已通过事件。等待提示可能保持到下一次工具/模型事件，
模型失败也可能只是可重试的单次请求。Stop 可能触发其他 hook 的续跑，随后 thinking 可恢复。
缺失 session/turn ID 的旧版载荷会被忽略，不把不完整事件归到任意会话。
带 agent_id 的子代理事件忽略；没有该字段的子代理工具事件可能与父会话交织。
同一会话的并行工具采用最近事件近似，不做完整工具计数。
脚本读取最多 1 MiB 的输入，只发送白名单字段；超大输入忽略。
每次发送最多等待 200 ms；关闭桌宠、端口不通或认证失败不影响 Codex 执行。
Stop 输出空 JSON 对象，其余观察事件无输出，均不返回权限决定。

## 本地协议与架构

```text
Codex hook → Python provider adapter → 127.0.0.1 UDP → Rust Bridge
                                                         ↓
                                            StateManager（会话归并、过期）
                                                         ↓
                                   get_ai_status 快照 → TS 展示 → Canvas
```

接收器只绑定 IPv4 loopback，开启才监听，关闭会 join 工作线程并释放端口。
UDP 使用小于等于 4096 字节的 JSON 数据报，成功接收回 `ok`；不重试，不保证投递。
认证失败、未知字段、非法枚举、错误版本、过长 ID、超过 ±30 秒的时间戳均丢弃。
不记录 token、提示词、聊天文本、工具参数、工具结果或全局按键内容。
这是同一操作系统用户信任边界内的本地原型，不对持有 token 的进程提供隔离。

```json
{
  "token": "<共享随机 token，仅运行时使用>",
  "event": {
    "version": 1,
    "source": "codex",
    "sessionId": "session-id",
    "turnId": "turn-id",
    "state": "working",
    "timestamp": 1796478000000
  }
}
```

`timestamp` 是发送时的 Unix 毫秒，示例时间需替换为当前时间。
状态集合为 idle/thinking/working/waiting/stopped/success/error。
最多保留 64 个会话；历史保留 30 分钟用于拒绝旧事件，同一时间同一状态的重复包不续期。
新 turn 以 thinking 接管；旧 turn 的完成不会覆盖新 turn。
活跃状态 15 分钟未收到事件即退回 idle，终态展示 4 秒。
长时间无事件的真实任务也会超时，这是防止崩溃后永久敲键盘的取舍。
乱序判断基于发送时间，不能完全恢复在 Codex 端并发执行的 hooks 的原始顺序。
前端每 400 ms 拉取一次快照（至多一个请求），因此重载、隐藏后恢复不依赖丢失的窗口事件。

## 向 Phase C 演进

Rust `ai/core.rs` 是会话状态的唯一所有者，`ai/mod.rs` 负责当前本地传输和接收校验；
TS `ai/presentation.ts` 管理状态展示，Canvas 只消费状态。未来 provider 复用 reducer 和动画，
不要通过模拟键盘输入或读取 Codex 私有日志获取状态。

已核对官方 [app-server 文档](https://learn.chatgpt.com/docs/app-server)，并用本机 CLI 的
`codex app-server generate-json-schema --out <dir>` 检查协议。
下一阶段由独立 provider 子进程持有 stdio 连接：initialize/initialized → thread/start 或
thread/resume → turn/start。归并 turn/started、item/started、turn/completed 和授权请求；
只有 turn/completed 的 completed 状态映射 success，failed 映射 error，interrupted 映射 idle。
这是一条由自建客户端拥有的会话连接，不能假设它是现有 Codex 桌面应用所有任务的旁路订阅接口。

Phase C 再新增 Chat UI、流式文本通道、持久化历史、会话选择、取消和授权响应界面。
模型输出和工具内容走独立消息通道，不扩展成向 UDP 状态包塞入聊天文本。
OpenAI Responses provider 与 Codex provider 分开持有认证，统一发布状态和会话消息；
凭证放系统安全存储，不放前端或状态包。本 PR 不实现聊天、模型调用、账号登录或自动授权。

## 自动验证

```sh
npm ci
npm run build
python3 -m unittest discover -s tests -v
npx playwright install chromium
npm run test:ui
cargo test --manifest-path src-tauri/Cargo.toml --locked
cargo check --manifest-path src-tauri/Cargo.toml --locked
cargo build --manifest-path src-tauri/Cargo.toml --locked
```

浏览器测试使用 Tauri 接口替身，覆盖动画和模式切换；Rust 测试覆盖真实 UDP 认证、大小限制、
畸形输入、状态隔离、过期、旧事件和端口释放。二者不能替代最终原生桌面与真实 Codex 手工验收。
已有 Chrome 可通过 `PLAYWRIGHT_CHROMIUM_EXECUTABLE` 指定完整可执行文件路径。
CI 在 macOS、Windows 上运行原生测试，并在 Linux 运行浏览器测试，不发布或合并。

### macOS 双击启动

应用也可从当前用户的 `~/Library/Application Support/YIERBUBU Codex/connection.json` 读取 `token` 和 `port`，因此安装到 `/Applications/YIERBUBU.app` 后无需命令启动器。该文件须归当前用户所有、权限为 `0600`，密钥不随应用打包。既有 Hooks 应读取同一份配置。显式设置 `YIERBUBU_AI_TOKEN` 时优先使用环境变量配置；无有效配置时联动不启动。此支持不会自动安装或信任 Hooks，也不会自动开启联动开关。

### 状态动作与真实按键

思考：随机字母键模拟打字与按键投影（仅渲染，不发送键盘事件、不输入文字）；执行工具：双爪敲键盘；等待授权：原有喝茶动画；停止响应或协议层成功：原有「摸鱼中」动画与原画文字；异常：摇头、惊讶表情。状态文字直接使用原动画的粗体、深棕色与白色外描边，不使用气泡。结束后隐藏额外状态文字，继续摸鱼，直到真实输入或新任务唤醒。Codex 状态不会触发持续出汗，减少动态效果时保留各状态的静态姿势。Stop 仍只代表停止响应，不会假装任务成功。

真实键盘的按键投影与 AI 动作独立：在思考、执行和等待授权时仍可投影，不会改变授权状态或触发系统按键。

真实键盘输入具有最高动作和投影优先级：按下期间及松开后的 900ms 内暂停 AI 模拟，清除模拟投影并映射实际按键；之后恢复当前 Codex 状态。
