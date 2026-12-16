# CoolStuffes - 高效工作流配置

> 一套提升 macOS 开发效率的个人配置集合

## 简介

本仓库收录了我在日常开发中使用的高效率配置文件，涵盖键盘映射、窗口管理、编辑器配置、Shell 环境等多个方面。

## 目录结构

```
CoolStuffes/
├── hammerspoon/     # macOS 自动化工具
├── karabiner/       # 键盘映射
├── lazyvim/         # Neovim 配置
├── ideavim/         # JetBrains IDE Vim 插件配置
├── zsh/             # Zsh 配置
├── opencode/        # OpenCode AI 助手配置
├── pi/              # Pi AI 编码助手配置
└── openclaw/       # OpenClaw 自定义技能
```

## 功能特性

| 工具 | 说明 |
|------|------|
| **Hammerspoon** | macOS 自动化脚本，包括应用快速切换、窗口管理等 |
| **Karabiner** | 键盘映射规则，自定义 Hyper Key、增强修饰键等 |
| **LazyVim** | Neovim 发行版配置，开箱即用的 IDE 体验 |
| **IDEAVim** | JetBrains IDE 的 Vim 模拟配置 |
| **Zsh** | Shell 环境配置，包含 oh-my-zsh 自定义 |
| **OpenCode** | OpenCode AI 助手的模型和提供商配置 |
| **Pi** | Pi AI 编码助手的模型提供商和环境变量配置 |
| **OpenClaw** | 自定义技能（金融资讯、股票价格查询） |

## 快速开始

### 部署配置

```bash
# 克隆仓库
git clone https://github.com/yourusername/CoolStuffes.git
cd CoolStuffes

# 部署 Hammerspoon
cp -r ./hammerspoon/* ~/.hammerspoon

# 部署 Karabiner
cp -r ./karabiner/* ~/.config/karabiner

# 部署 LazyVim
cp -r ./lazyvim ~/.config/nvim

# 部署 zsh
cp ./zsh/zshrc ~/.zshrc

# 部署 IDEAVim
cp ./ideavim/ideavimrc ~/.ideavimrc
```

### 备份配置

```bash
# 备份到仓库
cp -r ~/.hammerspoon/* ./hammerspoon
cp -r ~/.config/karabiner/* ./karabiner
cp -r ~/.config/nvim/* ./lazyvim
```

## 配置验证

### JSON 文件
```bash
python3 -m json.tool karabiner/karabiner.json > /dev/null
python3 -m json.tool opencode/opencode.json > /dev/null
```

### Lua 文件
```bash
luac -p hammerspoon/init.lua
luac -p lazyvim/init.lua
```

## Pi 模型提供商凭证

Pi 的 `models.json` 中通过环境变量（如 `$YS_TLY_API_KEY`、`$YS_ALIYUN_API_KEY`）引用 API 密钥，因此需要将这些环境变量加载到 Shell 中。请在你的 `~/.zshrc` 中添加以下内容：

```bash
# Load Pi model provider credentials.
if [[ -r "$HOME/.pi/agent/.env.zsh" ]]; then
  source "$HOME/.pi/agent/.env.zsh"
fi
```

这段代码的作用是：当 `~/.pi/agent/.env.zsh` 文件存在且可读时，自动 source 它。该文件中定义了 Pi 各模型提供商所需的 API 密钥环境变量。这样做的好处是：

- **安全性**：API 密钥不会被硬编码在 `models.json` 中提交到版本控制，避免密钥泄露
- **灵活性**：更换密钥只需修改 `.env.zsh` 文件，无需改动配置文件
- **可移植性**：不同机器可以使用不同的密钥，配置文件本身可以在机器间共享

> ⚠️ 注意：`pi/agent/env.zsh` 是模板文件，部署时需将其复制到 `~/.pi/agent/.env.zsh` 并填入真实的 API 密钥。

## 许可证

MIT License
