# 升职的阶梯（승급의 계단）— n8n 代理工作流

[English](README.md) · [한국어](README.ko.md) · **中文**

`stairs_design_loop.json` 是《升职的阶梯》代理流水线的 n8n 工作流版本。节点名称是韩文，因为项目本身使用韩文。

```
开始 → 准备 → Planner → Planner QA → 计划人工审核 ─┬ 批准 → Mechanics ─┬ Developer → Developer QA → 重做或通过 ─┐
                ↑                                  ├ 修改 ↺ Planner     └ Designer → Designer QA → 设计人工审核 ──┤
                └──────────────────────────────────┘ 停止 → 结束        ├ 批准 → 合流 → Publisher → 画面对照 QA → 结束
                                                                         ├ 重做 ↺ Designer
                                                                         └ 停止 → 结束
```

有两处需要等人：**计划审核**和**设计审核**。玩法机制、角色设计和故事板是冻结的，Planner 会拒绝修改它们的任务。

## 本文件夹内容

- `n8n_map.html`：用浏览器打开。可以逐步播放工作流（会在两处审核停下等你决定），并查看代理地图，支持英文、韩文和中文，离线也能打开。
- `agent_map_v11.png`：完整的代理地图（v11）。
- `stairs_design_loop.json`：要导入 n8n 的工作流。

## 在 n8n 中查看

只是查看的话，只需要 n8n。启动之前什么都不会运行。

1. **安装 n8n**（任选其一）：
   - Node.js 20 或更高版本：`npx n8n`
   - Docker：`docker run -it --rm -p 5678:5678 docker.n8n.io/n8nio/n8n`
   - 或在 https://n8n.io 使用 n8n Cloud 账号
2. **打开 n8n。** 本机安装的地址是 http://localhost:5678。第一次打开时会要求创建所有者账号，账号只保存在你的电脑上。
3. **导入文件。**
   - 点击 **Create workflow**（或 **+** → Workflow）。
   - 打开右上角的 **⋯** 菜单，选择 **Import from File…**，然后选 `stairs_design_loop.json`。
   - 或者用文本编辑器打开文件，全部复制，点一下空白画布，按 **Ctrl+V**（Mac 上是 **Cmd+V**）。
   - 命令行：`n8n import:workflow --input=stairs_design_loop.json`
4. **查看整张图。** 按 **Shift+1**，或点击画布下方的 **Fit view**。
   - 左上：开始（시작）、准备（준비）、Planner、Planner QA 和计划审核循环。
   - 中间：Mechanics，右侧上方是开发分支，下方是设计分支。
   - 右侧：合流（합류）、Publisher、画面对照 QA（화면 대조 QA）、结束（끝）。
5. **查看节点内部。** 双击节点，可以看到它调用的地址（`/node/<名称>`）、审核表单的字段和备注（notes）。备注写明了每一步做什么。

## 运行（可选）

每个节点都会调用项目的代理服务器，所以运行需要项目仓库：

1. 在仓库中运行：`python -m stairs_agents serve --port 8765 --replay replay_api`（不需要 API 密钥）。
2. 在 n8n 右上角打开 **Published**。
3. 从 **시작 양식**（启动表单）开始，或向 `http://localhost:5678/webhook/stairs-start` 发送 `POST`，内容为 `{"max_rounds":3,"request":"…"}`。
4. 每次审核时运行都会暂停。打开 http://127.0.0.1:8765/plan（计划审核）或 http://127.0.0.1:8765/review（设计审核），点击 **결정 양식 열기**（打开决定表单）。

没有代理服务器时，节点会以 "connection refused" 失败，但仍然可以查看流程图。

在项目仓库中，`python tools/n8n/export_map.py` 会生成本文件夹（JSON 是 `tools/n8n/stairs_design_loop.json` 的副本）。
