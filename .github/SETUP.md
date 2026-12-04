# GitHub Actions 自动同步配置

本项目有两个互不耦合的 GitHub Actions 工作流：

| 工作流 | 触发条件 | 做什么 |
|---|---|---|
| [`sync-docs.yml`](workflows/sync-docs.yml) | 每周一 10:00（北京时间）定时，或手动 | 爬取 Tushare 官方接口文档，有变化就更新 `reference/` 并开一个 auto-sync PR |
| [`sync-to-clawhub.yml`](workflows/sync-to-clawhub.yml) | 推送到 `master` 且 **`metadata.json` 有变化**（即版本号升级），或手动 | 发布到 ClawHub 并创建 GitHub Release |

**文档同步不等于发版。** ClawHub 不允许同一版本重复发布，所以接口文档的 auto-sync PR 合并后不会触发 ClawHub 发布；需要发布时，按下面「发版流程」升版本号即可。

## 一次性配置

### 1. 获取 ClawHub Token

```bash
clawhub login            # 本地执行
clawhub whoami           # token 通常存储在 ~/.config/clawhub/config.json
```

### 2. 配置 GitHub Secrets

仓库 **Settings → Secrets and variables → Actions → New repository secret**：

- **Name**: `CLAWHUB_TOKEN`
- **Value**: 上一步得到的 ClawHub token

`sync-docs.yml` 另外需要 `TUSHARE_ACCOUNT` / `TUSHARE_PASSWORD`（爬虫登录用），以及仓库设置 **Settings → Actions → General → Workflow permissions** 里勾选「Allow GitHub Actions to create and approve pull requests」，否则 auto-sync 只能推分支、开不了 PR。

## 发版流程

```bash
# 1. 升版本号（metadata.json 的 version 字段）
# 2. 提交并推送到 master
git add metadata.json
git commit -m "release: v2.1.1"
git push origin master
# 3. sync-to-clawhub.yml 自动执行：发布到 ClawHub → 校验 → 创建 GitHub Release
```

发布步骤会真实校验结果：ClawHub 发布或校验失败会让工作流失败（不再静默吞掉），修好后直接在 Actions 页面 **Run workflow** 重试；若该版本的 Release 已存在，重跑会直接跳过，不会报 `already_exists`。

## 排查

- **文档同步没开 PR**：看 `Sync Tushare Docs` 最近一次运行，以及仓库分支里是否只有 `docs/auto-sync-tushare` 而没有 PR（通常是上面的 Workflow permissions 没勾）。
- **改了文档但 ClawHub 没更新**：这是设计如此，见上文「文档同步不等于发版」。
- **改了 SKILL.md / scripts 但没发布**：同上，ClawHub 需要新版本号；升版本号后推 `metadata.json` 即触发。
- **ClawHub 页面**：https://clawhub.com/skill/tushare-finance
- **GitHub Releases**：https://github.com/StanleyChanH/Tushare-Finance-Skill-for-Claude-Code/releases

## 手动发布（备用方案）

```bash
clawhub publish . --slug tushare-finance --name "tushare-finance" --version 2.1.1 --changelog "手动发布"
```
