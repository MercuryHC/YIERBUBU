<div align="center">
  <img src="src-tauri/icons/icon.png" alt="YIERBUBU 一二和布布" width="88" height="88" />
  <h1>YIERBUBU · 一二和布布</h1>
  <p>
    <strong>轻量透明置顶的「一二和布布」桌面敲键盘宠物</strong><br />
    <sub>Rust + Tauri v2 + TypeScript Canvas 2D 打造 · 双角色交接换班 · 3D 透视按键投影 · 揉头爆汗互动 · 5 种生态摸鱼彩蛋</sub>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Version-v0.1.0-f28ba6?style=flat-square" alt="Version v0.1.0" />
    <img src="https://img.shields.io/badge/Tauri-v2%20%2B%20Rust-c98660?style=flat-square&logo=tauri&logoColor=fff" alt="Tauri v2 + Rust" />
    <img src="https://img.shields.io/badge/Frontend-TypeScript%20%2B%20Canvas%202D-583a2e?style=flat-square&logo=typescript&logoColor=fff" alt="TypeScript + Canvas 2D" />
    <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11%20%7C%20Web%20%E9%A2%84%E8%A7%88-818cf8?style=flat-square" alt="Platform Windows & Web" />
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-22c55e?style=flat-square" alt="MIT License" /></a>
  </p>

  <p>
    <a href="#demos"><strong>🎬 实机动态演示</strong></a> &nbsp;·&nbsp;
    <a href="#features"><strong>✨ 特色动画与彩蛋</strong></a> &nbsp;·&nbsp;
    <a href="#interactions"><strong>🎮 交互与待机机制</strong></a> &nbsp;·&nbsp;
    <a href="#settings"><strong>⚙️ 设置与系统托盘</strong></a> &nbsp;·&nbsp;
    <a href="#ai-companion"><strong>🤖 AI 联动使用说明</strong></a> &nbsp;·&nbsp;
    <a href="#quickstart"><strong>🛠️ 运行与打包安装</strong></a>
  </p>
</div>

<br />

<a id="demos"></a>

## 🎬 实机动态演示

<table>
  <tr>
    <td align="center" width="50%" valign="top">
      <img src="docs/demos/hero-yier-typing.webp" alt="一二实时敲键、粉光透视按键投影、连击爆汗与揉头互动演示" width="100%" />
      <br />
      <strong>🐼 一二 · 实时敲键 × 粉光投影 × 爆汗 &amp; 揉头</strong>
      <br />
      <sub>全局键鼠实时同步 · 连续速打 3 秒触发努力爆汗 · 左键按头软弹揉头</sub>
    </td>
    <td align="center" width="50%" valign="top">
      <img src="docs/demos/hero-character-switch.webp" alt="一二与布布双角色 4.7 秒专属交接换班及布布白光按键投影演示" width="100%" />
      <br />
      <strong>🔄 一二 ↔ 布布 · 4.7s 专属交接换班动画</strong>
      <br />
      <sub>跳下转椅跑动击掌交接 · 一二粉白键帽粉光 / 布布经典灰键帽白光</sub>
    </td>
  </tr>
</table>

---

<a id="features"></a>

## ✨ 核心特性与动态彩蛋

<table>
  <tr>
    <td align="center" width="50%" valign="top">
      <img src="docs/demos/demo-entrance-exit.webp" alt="开机从键盘后粗现出场与托盘退出一脚蹬桌下班动画演示" width="100%" />
      <br />
      <strong>✨ 开机「粗现」出场 × 🚪 托盘「蹬桌下班」退场</strong>
      <br />
      <sub>启动时从键盘后探头粗现就座 · 托盘退出时皱眉一脚蹬飞键盘，手写「下班」潇洒离场</sub>
    </td>
    <td align="center" width="50%" valign="top">
      <img src="docs/demos/demo-idle-fishing-phone.webp" alt="长待机自动轮换：一二转椅摸鱼与布布左右放风偷偷玩手机演示" width="100%" />
      <br />
      <strong>🐟 长待机轮换：转椅摸鱼 × 📱 偷偷玩手机</strong>
      <br />
      <sub>无操作满 2 分钟自动轮换：滑离工位翘脚拍大鱼「摸鱼中…」，或左右放风偷偷低头刷手机</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%" valign="top">
      <img src="docs/demos/demo-idle-drinks.webp" alt="短待机随机小憩：一二喝热茶与布布吸珍珠奶茶演示" width="100%" />
      <br />
      <strong>☕ 短待机小憩：喝热茶 × 🧋 吸珍珠奶茶</strong>
      <br />
      <sub>闲置 25–45 秒随机触发：端起热茶吹气啜饮露笑颜，或举起珍珠奶茶猛吸「滋~」</sub>
    </td>
    <td align="center" width="50%" valign="top">
      <img src="docs/demos/demo-sleep-settings.webp" alt="深夜或深度挂机趴桌打瞌睡惊醒以及独立设置窗与系统托盘预览" width="100%" />
      <br />
      <strong>💤 深夜趴睡惊醒 × ⚙️ 独立设置窗 &amp; 托盘控制</strong>
      <br />
      <sub>深夜或久坐不动自动趴桌飘 Zzz，键鼠一动立即惊醒回工位；从桌宠右键菜单进入设置</sub>
    </td>
  </tr>
</table>

- **🐼🐻 一二 & 布布双角色 + 交接换班**：依据标准三视图精细绘制，两只角色拥有专属配色键帽、小鼠与办公转椅；切换角色时完整播放 4.7 秒跳椅击掌换班动画。
- **⌨️ 全局键鼠同步 + 视线追踪 + 疾速爆汗**：即使焦点在其他应用，桌宠依然实时跟敲按键、滑动鼠标并随键位方向转动视线；连续快速敲击超过 3 秒还会努力冒汗。
- **✨ 3D 透视按键投影（默认关闭）**：开启后敲击键帽会沿原透视向上放大并伴随立体光柱淡出——**一二**为键帽同款粉光，**布布**为清爽白光。
- **🫶 治愈揉头 & 自由拖拽**：左键按住头部移动即可揉头（脑袋随方向软弹摇摆并眯眼享受），拖动身体或键盘自由摆放窗口位置，轻点键帽也能直接敲键。
- **🐟 5 种生态待机彩蛋 + 仪式感出入场**：覆盖喝热茶、喝珍珠奶茶、转椅摸鱼、放风玩手机、深夜趴桌打瞌睡，以及开机「粗现」与退出「蹬桌下班」专属演出。
- **🪶 轻量原生体验 & 无障碍适配**：透明无边框、不占任务栏、多屏位置记忆、防越界缩放，并自动尊重系统 `prefers-reduced-motion` 减弱动态效果设置。

---

<a id="interactions"></a>

## 🎮 交互操作与生态待机机制

### 桌面交互一览

| 操作方式 | 触发效果 |
| --- | --- |
| **左键按住头部拖动** | 揉一二 / 布布的头，脑袋随拖动方向软弹摇摆 |
| **左键拖动身体或键盘** | 自由移动透明桌宠窗口，自动记住跨屏位置 |
| **轻点桌宠键帽** | 直接触发对应键帽敲击与按键投影 |
| **全局敲键盘 / 移鼠标 / 滚轮** | 后台应用正常接收输入，桌宠实时同步敲键、握鼠与唤醒待机 |
| **右键点击角色（Windows / macOS）** | 打开快捷菜单，可进入设置、隐藏桌宠、暂停键鼠响应、开启鼠标穿透、重置位置或退出 |
| **右键点击 macOS 程序坞中的桌宠图标** | 显示已隐藏的桌宠，或关闭鼠标穿透以恢复点击 |
| **桌宠已隐藏或开启穿透时点按 macOS 程序坞图标** | 重新显示桌宠并恢复鼠标点击 |
| **右键点击系统托盘图标** | 呼出 Windows 托盘快捷菜单（显示/隐藏、暂停、穿透、重置、退出） |

### 生态待机时间轴

| 待机阶段 | 触发条件 | 演出动作 |
| --- | --- | --- |
| **短待机小憩** | 闲置 25–45 秒（35% 概率，3 分钟冷却） | 随机播放 **☕ 喝热茶** 或 **🧋 喝珍珠奶茶** |
| **长待机摸鱼** | 常规时段连续无操作满 2 分钟 | 自动轮换 **🐟 转椅摸鱼** 与 **📱 偷偷玩手机** |
| **深夜 / 深度打盹** | 深夜 `23:00–05:00` 满 2 分钟，或任意时段满 8 分钟 | 进入 **💤 趴桌打瞌睡**（飘 Zzz），任意键鼠输入即刻惊醒回工位 |

---

<a id="settings"></a>

## ⚙️ 独立设置与系统托盘

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>🎛️ 独立设置窗口（右键角色后选择「设置…」）</strong>
      <ul>
        <li><strong>角色切换</strong>：在「一二」与「布布」间实时交接切换</li>
        <li><strong>无级缩放</strong>：<code>25%</code> – <code>150%</code> 实时调整窗口尺寸，自动夹紧防止越出屏幕</li>
        <li><strong>始终置顶</strong>：一键开关窗口置顶层级</li>
        <li><strong>按键投影</strong>：一键开关立体光柱与浮起键帽投影（默认关闭）</li>
        <li><strong>键鼠方向</strong>：默认「正向」，选择「反向」可将键盘和鼠标转向一二或布布</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <strong>📌 Windows 系统托盘菜单（右键一二头像）</strong>
      <ul>
        <li><strong>设置</strong>：快速唤起独立设置窗口</li>
        <li><strong>隐藏 / 显示桌宠</strong>：随时收起或恢复桌宠画面</li>
        <li><strong>暂停 / 恢复键鼠响应</strong>：临时停止监听键鼠动作</li>
        <li><strong>开启 / 关闭鼠标穿透</strong>：穿透点击下方窗口，办公游戏零遮挡</li>
        <li><strong>重置位置 / 退出</strong>：一键归位主屏右下角，或播放「蹬桌下班」动画后退出</li>
      </ul>
    </td>
  </tr>
</table>

> [!NOTE]
> **本地隐私与配置持久化**：其他窗口获得焦点时，所有键盘与鼠标输入仍由前台应用正常接收，桌宠仅在本机内存中使用动作事件驱动画面动画，不记录也不上传任何输入内容。所有偏好设置与窗口坐标自动保存在 `%APPDATA%\local.yierbubu.app\desktop.json`。

---

<a id="ai-companion"></a>

## 🤖 AI 联动使用说明（Codex · Phase A）

桌宠可以跟随 **本机 Codex Hooks** 展示工作状态。此功能默认关闭，需要使用包含本功能的桌面构建；旧版发行包不一定包含。纯浏览器预览无法连接原生接收器。当前是状态联动，尚不支持在桌宠内聊天，也不会自动读取普通 ChatGPT 对话或云端任务。

### 动态效果预览

一二和布布都支持 AI 状态联动，等待与休息动作各有不同，可在 **设置 → 外观 → 角色** 中切换。

<table>
  <tr><th width="50%">一二</th><th width="50%">布布</th></tr>
  <tr>
    <td align="center"><strong>思考 · 随机字符打字</strong><br><img src="docs/images/codex-thinking.gif" width="360" alt="一二：思考 · 随机字符打字"><br><sub>模拟字符只用于动画，不向任何应用输入文字。</sub></td>
    <td align="center"><strong>思考 · 随机字符打字</strong><br><img src="docs/images/codex-bubu-thinking.gif" width="360" alt="布布：思考 · 随机字符打字"><br><sub>模拟字符只用于动画，不向任何应用输入文字。</sub></td>
  </tr>
  <tr>
    <td align="center"><strong>等待授权 · 喝茶</strong><br><img src="docs/images/codex-waiting.gif" width="360" alt="一二：等待授权 · 喝茶"><br><sub>操作仍由你在 Codex 中确认。</sub></td>
    <td align="center"><strong>等待授权 · 喝奶茶</strong><br><img src="docs/images/codex-bubu-waiting.gif" width="360" alt="布布：等待授权 · 喝奶茶"><br><sub>操作仍由你在 Codex 中确认。</sub></td>
  </tr>
  <tr>
    <td align="center"><strong>响应结束 · 摸鱼中</strong><br><img src="docs/images/codex-fishing.gif" width="360" alt="一二：响应结束 · 摸鱼中"><br><sub>沿用原动画和文字；响应结束不代表任务成功。</sub></td>
    <td align="center"><strong>响应结束 · 玩手机</strong><br><img src="docs/images/codex-bubu-phone.gif" width="360" alt="布布：响应结束 · 玩手机"><br><sub>沿用原动画和文字；响应结束不代表任务成功。</sub></td>
  </tr>
  <tr>
    <td align="center"><strong>真实输入优先 · H 键接管</strong><br><img src="docs/images/codex-input-priority.gif" width="360" alt="一二：真实输入优先 · H 键接管"><br><sub>随机打字 → 按住 H → 松开约 0.9 秒 → 恢复。</sub></td>
    <td align="center"><strong>真实输入优先 · H 键接管</strong><br><img src="docs/images/codex-bubu-input-priority.gif" width="360" alt="布布：真实输入优先 · H 键接管"><br><sub>随机打字 → 按住 H → 松开约 0.9 秒 → 恢复。</sub></td>
  </tr>
</table>

动图使用本分支的实际动画渲染器录制，以演示事件切换状态；H 键片段注入与原生监听相同的按键事件，展示接管时序。实际使用时，状态来自本机 Codex Hooks，键鼠事件来自你的真实操作。

### 开启联动：桌宠内一键配置

1. 安装并登录支持 Hooks 的本机 Codex，确保电脑已有 **Python 3.9+**。
2. 右键桌宠 → **设置 → AI 伴侣 → 一键配置联动**。桌宠自动安装现有 Hook 脚本、生成或复用密钥、备份并合并配置，完成后开启联动；不需要复制脚本或编辑 JSON。
3. 在 Codex 的 Hooks 界面（CLI 输入 `/hooks`）审阅并信任桌宠脚本，然后开启一次任务。桌宠设置出现 **“已收到 Codex 事件，联动正常”** 即表示链路已打通。需要浮起字符时，再开启 **按键投影**。

后续从“应用程序”双击桌宠即可。重复点击 **检查并修复配置** 不会添加重复条目；已有密钥、端口和其他 Hooks 保留。配置位置与备份位置可在设置中展开查看。更新脚本后，Codex 可能要求重新确认信任，桌宠不会代你确认。

支持 macOS 和 Windows。缺少 Python 时会提示安装；没有检测到真实事件时只显示“等待 Codex 首个事件”，不会把本机监听成功当成联动成功。已有 `CODEX_HOME` 配置会沿用；使用自定义目录时，启动桌宠的环境须包含该变量。

一键配置从 **v0.2.0** 起提供：[下载 macOS 安装包](https://github.com/MercuryHC/YIERBUBU/releases/tag/v0.2.0)。旧版桌宠仍需[手动配置](docs/codex-companion.md#快速运行macos)。运行原理、路径与排错见 [Codex 联动指南](docs/codex-companion.md)。

### 状态与动作

| Codex 状态 | 桌宠表现 |
| --- | --- |
| 思考 / 等待模型响应 | 随机字母键模拟打字；开启按键投影后显示模拟字符 |
| 执行工具 | 更快的双爪敲键盘动作 |
| 等待授权 | 一二喝茶，布布喝奶茶，显示等待授权文字；不会替你批准操作 |
| 停止响应 / 协议层成功 | 一二使用原有「摸鱼中」动画和文字，布布玩手机；新任务或真实输入可唤醒 |
| 模型请求异常 | 摇头、惊讶表情与异常提示；重试后可恢复 |

**真实键鼠输入优先。** 你敲键盘时，桌宠清除模拟投影，映射真实按键；长按期间暂停 AI 模拟，松开约 **0.9 秒**后恢复当前状态。移动鼠标或触摸板、点击、滚动也会暂停 AI 打字，恢复握鼠跟随；停止操作约 **0.9 秒**后恢复 AI 动作。模拟字母只是 Canvas/DOM 动画，不发送系统按键，也不会向聊天框、编辑器或终端输入文字。状态文字沿用原动画的粗体与白色描边，不使用气泡；工作状态不会持续冒汗，玩手机保留原动画表情。

`Stop` 只表示响应停止，**不等于任务成功**；摸鱼、玩手机都是休息动作，不是成功判定。等待授权会持续到下一次相关事件；长时间无事件的状态会过期。减少动态效果时使用静态姿势。

### macOS 真实键鼠不生效时

AI 动画不需要输入监控权限，但**跨应用真实键鼠跟随需要**。在系统设置 → **隐私与安全性 → 输入监控**允许当前安装的 YIERBUBU，并退出重开。桌宠设置应显示“桌宠可在后台响应键鼠”。

如果系统开关已开启、桌宠仍显示“请求授权”，尤其是替换自行构建的应用后，请移除旧的 YIERBUBU 授权条目，重新添加当前的 `/Applications/YIERBUBU.app`、开启权限并重启。验证时应在其他应用里用**实体键盘**输入，并移动鼠标或触摸板、点击和滚动；确认真实操作能接管，停下后 AI 动作恢复。不能只用桌宠窗口内的按键测试代替。

### 隐私与关闭

事件桥只监听本机 `127.0.0.1`，使用共享密钥验证，只传递状态、会话及轮次标识和时间，不传递提示词、聊天内容、工具参数或结果。密钥不要提交到仓库。桌宠不记录或上传真实按键内容。

关闭 **联动 Codex** 会停止监听、清空会话并恢复普通键鼠跟随；脚本发送失败不会阻止 Codex 工作。要完全卸载联动，另外移除你添加的 Hook 条目，保留其他 Hooks。

完整配置、演示命令与已知限制见 [Codex 联动指南](docs/codex-companion.md)。

---

<a id="quickstart"></a>

## 🛠️ 本地运行与 Windows 打包安装

前置环境：**Node.js 18+**、**Rust (`cargo`)**（仅桌面端构建需要；纯浏览器预览只需 Node.js）。

```bash
# 1. 安装依赖
npm install

# 2. 启动桌面透明桌宠（Tauri v2 开发模式，默认占用 1420 端口）
npm run tauri:dev

# 或：仅在浏览器中快速预览（与桌面开发模式共用 1420 端口）
npm run dev
```

### 打包 Windows 标准安装程序

```bash
npm run tauri:build
```

构建完成后，会在以下路径生成标准 **NSIS 安装包**：

```text
src-tauri/target/release/bundle/nsis/YIERBUBU_<版本>_x64-setup.exe
```

<details>
<summary>📦 <b>安装、卸载与跨版本覆盖升级说明</b></summary>

<br />

- 安装包会将程序安装至独立目录，自动创建快捷方式，并在 Windows「已安装的应用」中注册标准卸载项。
- 后续版本升级只需更新版本号并重新执行 `npm run tauri:build`，直接运行新版安装程序即可**覆盖升级并完整保留用户配置**（`%APPDATA%\local.yierbubu.app\desktop.json`）。
- 如需校验前端 TypeScript 与 Vite 产物，可单独执行 `npm run build`。

</details>

---

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
