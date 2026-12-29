# AGPL-3.0 协议替换、署名统一与仓库公开实施计划

- 日期：2026-12-29
- 工作区根目录：`D:\项目\建模\生物机电`
- Git 仓库：`QianQianLuLu1/HNBEMC`（远程 `https://github.com/QianQianLuLu1/HNBEMC.git`，默认分支 `main`）
- 目标：在仓库根目录提供 AGPL-3.0 官方全文（项目版权/作者署名统一为“宋博睿”），同步所有 README 协议说明，提交并推送全部修改，确保本地工作区干净，并将 GitHub 仓库可见性改为公开（PUBLIC）。

## 1. 现状核查

- 根目录当前**不存在** `LICENSE`、`LICENCE` 或 `COPYING` 文件；Git 跟踪的 README 仅有 `.github/README.md`（GitHub 仓库首页使用该文件，因此其中指向根目录文件的链接需写为 `../LICENSE`）。
- 本地另有 3 个被 `.gitignore` 忽略的源 README：`README.md`、`东湖校区_实景精修版\README.md`、`东湖校区_实景精修版_V3\README.md`。它们同步修改但不会使 Git 工作区变脏。
- `东湖校区_实景精修版_V3\reports\audit\解压复测\...` 为验收解压产物，各 ZIP 及 `.blend` 为本地忽略的分发/存档产物，不属于源文件，保持原样不改。
- 磁盘源目录（排除 `.git`、`.deps`、压缩包和解压复测产物）中不存在 `package.json`、`pyproject.toml`、`setup.py`、`setup.cfg`、`Cargo.toml`、`go.mod`、`composer.json` 等包配置文件，因此无 `license` 字段可改；仅保留第三方数据的 ODbL 1.0 权利声明。
- 仓库当前 `visibility = PRIVATE`、`licenseInfo = null`；`gh` CLI 位于 `C:\Program Files\GitHub CLI\gh.exe`，全局未登录，但 Git Credential Manager 存有 `QianQianLuLu1` 的有效 HTTPS 凭据。

## 2. 依赖声明

本任务不新增任何项目运行时依赖，仅复用本机已有成熟工具与官方文本：

1. Git（含 Git Credential Manager，用于 HTTPS 推送和临时读取凭据）。
2. `curl`（首选 GNU 官方地址 `https://www.gnu.org/licenses/agpl-3.0.txt`，使用 `-fSL` 失败即报错；实测本网络对 gnu.org 返回 502，已启用预案回退到 GitHub 官方维护的 `https://raw.githubusercontent.com/github/choosealicense.com/gh-pages/_licenses/agpl-3.0.txt` 中的原版全文，其正文 SHA-256 固定为 `7f8f48e4266aa8fd3033dfaa4bb7f6e83a60c6e099f82d4959b81de90e67cd8f`）。
3. `C:\Program Files\GitHub CLI\gh.exe`（通过单次进程环境变量 `GH_TOKEN` 注入凭据，不写入磁盘配置；用于查询/修改仓库可见性及验证远端结果）。
4. Python 3.13（仅标准库 `hashlib`、`json`、`pathlib`、`urllib.request`，用于文件字节级哈希校验、JSON 解析和参数断言）。
5. 许可证官方全文内部保留 FSF 对**许可证文本本身**的原始版权声明及末尾 `<year> <name of author>` 使用说明模板占位符，以保证许可证条款不被篡改、可被 GitHub Licensee 正确识别为 AGPL-3.0；项目自身的版权/作者署名在文件首行及所有 README 中统一声明为 `Copyright (C) 2026 宋博睿` / `宋博睿`。

## 3. 启动与执行说明

按以下顺序执行（PowerShell 或 Git Bash 均可读取文件；命令示例为 Git Bash）：

1. 编写并保存本计划文件。
2. 下载官方 AGPL-3.0 全文到内存/临时变量，写入根目录 `LICENSE`：首行为 `Copyright (C) 2026 宋博睿`，空一行后接 GNU 官方全文，UTF-8 无 BOM、LF 换行。
3. 在 `.github\README.md` 及 3 个本地 README 末尾追加唯一的 `## 开源协议` 段落：声明版权/作者为宋博睿、协议为 `AGPL-3.0`、链接指向存在的 `LICENSE`，并保留 OpenStreetMap ODbL 1.0、校方照片/字体等第三方权利边界说明。若已存在 `## 开源协议` 段落则原位更新而非重复追加（保证幂等）。
4. 运行本文第 7 节的本地验证（正常、边界、异常三类用例），全部通过后再执行 `git add LICENSE .github/README.md docs/plans/2026-12-29-agpl3-license-and-public-repo.md`、提交（commit message：`chore: 采用 AGPL-3.0 协议并统一署名宋博睿`）并推送到 `origin main`。
5. 确认本地 HEAD 与 `origin/main` 一致且 `git status --porcelain` 为空后，使用 `gh repo edit QianQianLuLu1/HNBEMC --visibility public --accept-visibility-change-consequences` 改为公开。
6. 验证远端可见性为 `PUBLIC`、匿名 HTTP 访问返回 200、远端 `LICENSE` 可匿名下载且字节与本地一致；GitHub 许可证识别存在缓存延迟时通过 `gh api repos/QianQianLuLu1/HNBEMC/license` 查询确认。最后再次确认 `git status` 干净。

## 4. 子任务定义（文件完整路径、输入输出与验收标准）

### 子任务 T1：生成根目录 AGPL-3.0 LICENSE
- 修改文件完整路径：`D:\项目\建模\生物机电\LICENSE`（新建）
- 输入：GNU 官方 `https://www.gnu.org/licenses/agpl-3.0.txt` 原始文本；署名参数 `宋博睿`、年份 `2026`。
- 输出：UTF-8 无 BOM、LF 换行文本，首行 `Copyright (C) 2026 宋博睿`，其后逐字节等于官方全文（去除末尾多余空行后换行一致）。
- 验收标准：文件首行精确匹配；从 `GNU AFFERO GENERAL PUBLIC LICENSE` 起至文件末尾与官方原文完全一致（SHA-256 相等）；包含 `Version 3, 19 November 2007`、`END OF TERMS AND CONDITIONS`；GitHub 远端后续识别为 `AGPL-3.0`。

### 子任务 T2：更新仓库首页 README
- 修改文件完整路径：`D:\项目\建模\生物机电\.github\README.md`
- 输入：现有 Markdown 内容、T1 产出的 `LICENSE` 相对位置（`.github` 的上级目录）。
- 输出：新增/更新 `## 开源协议` 段落，含链接 `[GNU Affero General Public License v3.0（AGPL-3.0）](../LICENSE)`、`宋博睿` 版权署名以及 ODbL 1.0/第三方素材权利说明。
- 验收标准：仅含 1 个 `## 开源协议` 标题；链接目标解析后真实存在；原有地图 ODbL 声明保留；编码 UTF-8 无 BOM。

### 子任务 T3：同步本地被忽略的 3 个 README
- 修改文件完整路径：
  - `D:\项目\建模\生物机电\README.md`（链接 `LICENSE`）
  - `D:\项目\建模\生物机电\东湖校区_实景精修版\README.md`（链接 `../LICENSE`）
  - `D:\项目\建模\生物机电\东湖校区_实景精修版_V3\README.md`（链接 `../LICENSE`）
- 输入：各文件原内容与 T1 的 `LICENSE`。
- 输出：各文件末尾含且仅含 1 个 `## 开源协议` 段落，协议名 `AGPL-3.0`、版权/作者 `宋博睿`、正确的相对许可证链接、第三方素材权利说明。
- 验收标准：4 个源 README（含 T2）的协议说明一致；重复执行追加逻辑不会产生重复标题；这些忽略文件修改前后 `git status --porcelain` 不受其影响。

### 子任务 T4：核对包配置 license 字段
- 修改文件完整路径：无（经检索确认 `D:\项目\建模\生物机电` 源目录下不存在 `package.json`、`pyproject.toml`、`setup.py`、`setup.cfg`、`Cargo.toml`、`go.mod`、`composer.json`）。
- 输入：磁盘全量清单文件检索结果。
- 输出：计划文档中的核查结论；不伪造或新增包清单。
- 验收标准：再次检索确认无遗漏的包配置文件；若发现则其 `license` 字段必须为 `AGPL-3.0`（或对应生态的 `AGPL-3.0-only`）。

### 子任务 T5：提交并推送全部修改，确保工作区干净
- 修改文件完整路径：Git 索引与提交对象涉及 `D:\项目\建模\生物机电\LICENSE`、`D:\项目\建模\生物机电\.github\README.md`、`D:\项目\建模\生物机电\docs\plans\2026-12-29-agpl3-license-and-public-repo.md`；本地 `.git\refs` 更新（不手改）。
- 输入：T1–T4 验收通过的变更、当前分支 `main`、远程 `origin`。
- 输出：新提交被推送到 `origin/main`。
- 验收标准：`git status --porcelain` 输出为空；`git rev-parse HEAD` 等于 `git rev-parse origin/main`；远端默认分支提交包含 `LICENSE`。

### 子任务 T6：将 GitHub 仓库可见性改为公开
- 修改文件完整路径：无本地文件修改；远端对象为 GitHub 仓库 `QianQianLuLu1/HNBEMC` 的仓库设置。
- 输入：通过 Git Credential Manager 获取并仅注入当前进程环境变量 `GH_TOKEN` 的凭据；`--visibility public --accept-visibility-change-consequences` 参数。
- 输出：GitHub 仓库 `visibility` 为 `PUBLIC`。
- 验收标准：`gh repo view QianQianLuLu1/HNBEMC --json visibility,isPrivate` 返回 `visibility=PUBLIC`、`isPrivate=false`；无凭据 `curl https://api.github.com/repos/QianQianLuLu1/HNBEMC` 返回 HTTP 200；匿名访问 `raw.githubusercontent.com` 上的 `LICENSE` 返回 200 且与本地内容一致。

## 5. 错误处理规范

1. Shell 关键步骤启用 `set -euo pipefail`；下载使用 `curl -fSL`，任何非零退出码立即终止后续步骤并打印非敏感错误摘要。
2. 凭据只通过管道在内存中读取并赋给单次命令的 `GH_TOKEN`，**禁止** `echo`、写入临时文件或写入仓库文件；若凭据缺失或 `gh api user` 返回非 `QianQianLuLu1`，立即停止，不执行推送或可见性变更。
3. 顺序约束：本地文件验证未全部通过 → 不 commit/push；推送未完成或远端提交不一致 → 不切换公开；可见性修改失败 → 保留现场（不重复强推、不 force push），如实向用户报告失败步骤和 GitHub 返回信息。
4. 不修改或重打包忽略的大型 ZIP、`.blend`、验收解压复测产物，避免无关二进制变更与校验清单失效。
5. GitHub 的 `licenseInfo` 自动扫描有短暂延迟：仓库公开和 `LICENSE` 可访问是硬验收项，`licenseInfo` 查询结果如实记录。

## 6. 参数校验规则

- 工作区路径校验：所有写入的绝对路径解析后必须位于 `D:\项目\建模\生物机电` 内；远程仓库名精确等于 `QianQianLuLu1/HNBEMC`，当前分支必须等于 `main`。
- 协议参数：SPDX/简称统一使用 `AGPL-3.0`，完整名 `GNU Affero General Public License v3.0`；官方全文起始锚点必须包含 `GNU AFFERO GENERAL PUBLIC LICENSE` 与 `Version 3, 19 November 2007`，结尾包含 `END OF TERMS AND CONDITIONS`（正文全长应在 33,000–36,000 字符之间）。
- 署名参数：文件首行必须严格为 `Copyright (C) 2026 宋博睿`，README 中作者/版权人必须为 `宋博睿`，不得残留其他项目作者署名（FSF 许可证文本原始声明除外）。
- README 链接参数：每个 README 的许可证相对链接解析后的真实路径必须等于根目录 `LICENSE` 的绝对路径；`## 开源协议` 标题计数必须恰好为 1。

## 7. 覆盖三类场景的基础测试用例

以下测试全部在推送/公开前由本地 Python 断言执行；远端公开后再执行远端正常场景断言。

### A. 正常场景（Normal）
- **N1 协议全文一致性**：读取 `LICENSE` 原始字节，断言无 UTF-8 BOM、无 `\r\n`，首行为 `Copyright (C) 2026 宋博睿`；余下正文与 GNU 官方下载文本的正文 SHA-256 完全一致。预期：通过。
- **N2 README 一致性**：遍历 4 个源 README，断言各自恰好包含 1 个 `## 开源协议`，包含 `AGPL-3.0` 与 `宋博睿`，解析 Markdown 链接后指向真实存在的根目录 `LICENSE`。预期：通过。
- **N3 远端提交与公开状态**（推送和公开后执行）：匿名访问仓库 API 返回 200 且 `visibility == "PUBLIC"`、`private == false`；`git status --porcelain` 为空且 `HEAD == origin/main`。预期：通过。

### B. 边界场景（Boundary）
- **B1 幂等性**：对 README 的 `## 开源协议` 更新函数重复执行两次，输出字节完全相同、标题计数仍为 1。预期：通过。
- **B2 第三方许可边界共存**：断言 4 个 README 原有 ODbL 1.0 声明仍存在，未被 AGPL-3.0 声明覆盖；解压复测产物 README 与 ZIP 的 mtime/哈希不变。预期：通过。
- **B3 换行与编码边界**：断言 `LICENSE` 与 `.github/README.md` 均为 UTF-8 无 BOM，LICENSE 正文无回车符 `\r`，文件以单个换行结尾。预期：通过。

### C. 异常场景（Exception，使用负样本在内存中测试断言逻辑，不破坏真实文件）
- **E1 截断/篡改协议文本**：构造删除 `END OF TERMS AND CONDITIONS` 或替换任意一个正文单词的负样本进行哈希与锚点校验，断言校验函数抛出异常并返回非零失败结果。预期：按预期拒绝。
- **E2 错误署名或失效链接**：构造署名改为他人姓名、或链接指向不存在文件 `LICENCE`、或重复两个 `## 开源协议` 的负样本进行校验，断言全部被拒绝。预期：按预期拒绝。
- **E3 仓库/分支参数防误操作**：将目标仓库参数替换为非 `QianQianLuLu1/HNBEMC` 或当前分支模拟为非 `main` 执行前置守卫函数，断言在调用任何写远程命令前即抛出异常。预期：按预期拒绝。
