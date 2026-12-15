# 把 LazyVim 配置成 Python IDE

这份指南适用于用 uv 管理依赖的 Python 项目。以 `ai-agent` 为例，项目根目录包含 `pyproject.toml` 和 `uv.lock`。下文的终端命令都从这个目录执行。

## 1. 同步依赖并确认解释器

```zsh
uv sync
uv run python -c 'import sys; print(sys.executable)'
uv run python -c 'import deepagents, deepagents.middleware, langchain.chat_models'
```

第一条命令同步项目环境，第二条打印解释器路径，通常是项目下的 `.venv/bin/python`。第三条直接验证编辑器报错的几个模块，成功时没有输出。

如果出现 `ModuleNotFoundError`，先检查 `pyproject.toml` 是否声明了相关依赖。只有确认项目需要某个包、且尚未声明时，才用 `uv add <包名>` 添加。例如，缺少 `deepagents` 时执行 `uv add deepagents`。

[uv 项目运行文档](https://docs.astral.sh/uv/concepts/projects/run/)

## 2. 启用 Python Extra

1. 在 LazyVim 运行 `:LazyExtras`，找到 `lang.python`，按 `x` 启用。
2. 完全退出 Neovim，然后从项目根目录运行 `nvim .`。等待插件和工具安装完成。
3. 打开一个 `.py` 文件，运行 `:VenvSelect`，选择第一步打印的 uv 环境解释器。
4. 运行 `:LspInfo`，确认当前 Python 缓冲区已连接 `pyright` 和 `ruff`。如果工具没装好，运行 `:Mason` 查看安装状态。

默认配置中，Pyright 提供补全、定义跳转和类型检查，Ruff 提供 lint 和格式化。可以用 `gd` 测试定义跳转，用 `K` 查看符号文档，用 `<leader>cf` 手动格式化当前文件。

[LazyVim Python Extra](https://www.lazyvim.org/extras/lang/python)

## 3. 运行、测试和调试

从项目根目录用 uv 运行模块。以下测试命令适用于项目已安装 pytest 的情况。

```zsh
uv run python -m learn_deepagents.starter.middleware_03
uv run pytest
uv run pytest -k test_name
```

需要断点调试时，在 `:LazyExtras` 启用 `dap.core` 并重启。Python Extra 会接入 debugpy，可用 `:Mason` 查看其安装状态。在代码行上按 `<leader>db` 切换断点，按 `<leader>dc` 选择调试配置或继续运行。使用自定义调试配置时，将被调试程序的解释器指向项目的 `.venv/bin/python`。

[LazyVim 调试配置](https://www.lazyvim.org/extras/dap/core)

## 4. 导入仍标红时

| 现象 | 检查方式 |
| --- | --- |
| `uv run python` 也无法导入 | 检查依赖声明和 `uv sync` 的输出。 |
| uv 能导入，但 Pyright 仍提示找不到包 | 检查 `:LspInfo` 中的项目根目录，然后用 `:VenvSelect` 重新选择 uv 打印的解释器。 |
| `:VenvSelect` 看不到项目环境 | 确认已运行 `uv sync`，并且 Neovim 从项目根目录启动。若项目使用默认的根目录下 `.venv`，也可在项目的 Pyright 配置中指定它。 |

如果团队统一使用项目根目录下的 `.venv`，可把下面两项合并到现有的 `pyproject.toml` 中。若项目已有 `pyrightconfig.json`，就在那个文件中配置对应字段。

```toml
[tool.pyright]
venvPath = "."
venv = ".venv"
```

修改后重启 Neovim，重新打开 Python 文件，确认导入告警消失，并试一次第三方包的定义跳转。

[Pyright 配置文档](https://github.com/microsoft/pyright/blob/main/docs/configuration.md)
