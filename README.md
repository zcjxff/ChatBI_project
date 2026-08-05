# CommerceLens：电商用户行为分析与 ChatBI 平台

[![Vue 3](https://img.shields.io/badge/Vue-3-4FC08D?logo=vuedotjs&logoColor=white)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.4-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![License: CC BY--NC--SA 4.0](https://img.shields.io/badge/Data%20License-CC%20BY--NC--SA%204.0-lightgrey)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

基于阿里云天池公开淘宝用户行为数据构建的独立数据分析作品，覆盖数据质量检查、MySQL 分析建模、FastAPI 分析接口、Vue 可视化看板与 Qwen3.7-Plus 智能问数。

> 项目仅用于学习、研究与非商业展示，不是淘宝官方项目或企业内部生产系统。

## English Overview

CommerceLens is a portfolio-grade e-commerce behavior analytics and secure ChatBI project built from the public Taobao User Behavior dataset. It demonstrates data-quality validation, deterministic user-level sampling, MySQL aggregate modeling, FastAPI analytics APIs, Vue dashboards, and Qwen-powered text-to-SQL with layered SQL safeguards.

- Live demo: [CommerceLens Dashboard](https://zcjxff.github.io/commercelens-demo/)
- Dataset: 100.15M original events, with a reproducible 1% user-level development sample
- ChatBI evaluation: 25 standard questions, 85% SQL execution success and result correctness in the first evaluation round
- Note: the public demo is snapshot-based; it does not expose a database or call an LLM service.

## 在线演示

- 演示地址：[CommerceLens Dashboard](https://zcjxff.github.io/commercelens-demo/)
- 说明：公开演示使用聚合快照和已评估的标准问数结果，不连接线上 MySQL 或大模型服务，因此不会暴露数据源或产生模型调用费用。

![CommerceLens 看板与 ChatBI 演示](design-audit/commercelens-dashboard-chatbi-demo.gif)

## 核心能力

- 对 100,150,807 条原始行为记录完成数据质量检查，识别并过滤 55,576 条超出官方时间范围的数据。
- 基于 `user_id % 100 = 0` 进行用户级确定性抽样，保留 1% 用户的完整行为路径。
- 建立用户行为事实表及每日、小时、品类、用户画像 4 张 MySQL 汇总表。
- 提供核心指标、行为趋势、行为结构、品类排名与用户分层分析。
- 接入阿里云百炼 Qwen3.7-Plus，实现自然语言生成 SQL、查询执行与结果解释。
- 通过 SQL AST 白名单、只读数据库账号、5 秒查询超时和 200 行结果限制保护 ChatBI 链路。
- 建立 25 个标准问题评估集，首轮 SQL 执行成功率与结果正确率均为 85%，超范围问题拒绝率为 100%。

## 功能截图

| 品类分析 | 用户分析 |
|---|---|
| ![品类分析](design-audit/10-category-analysis.jpg) | ![用户分析](design-audit/11-user-analysis.jpg) |

| 智能问数结果：结论、生成 SQL 与图表 |
|---|
| ![智能问数结果](design-audit/12-chatbi-drawer-result.jpg) |

## 系统架构

```text
公开 CSV 数据
  -> Python 数据检查、时间过滤与用户级抽样
  -> MySQL 行为事实表
  -> 每日 / 小时 / 品类 / 用户画像汇总表
  -> FastAPI 分析接口 + ChatBI 安全链路
  -> Vue 3 + Ant Design Vue + ECharts 数据看板

ChatBI：自然语言问题
  -> Qwen3.7-Plus 生成 SQL
  -> SQLGlot AST 安全校验
  -> 只读 MySQL 查询
  -> 结论、表格与图表建议
```

## 技术栈

| 分层 | 技术 |
|---|---|
| 数据处理 | Python、CSV、MySQL Connector |
| 数据库 | MySQL 8.4、事实表、预聚合汇总表 |
| 后端 | FastAPI、Pydantic、Uvicorn |
| ChatBI | Qwen3.7-Plus、DashScope、SQLGlot |
| 前端 | Vue 3、TypeScript、Vite、Ant Design Vue、ECharts |
| 评估 | 标准 SQL 对照、25 个标准问题、JSON/Markdown 报告 |

## 数据范围与口径

当前开发样本是公开数据的 1% 用户级样本，时间范围为 2017-11-25 至 2017-12-03。

| 指标 | 当前值 |
|---|---:|
| 样本行为记录 | 1,001,832 |
| 活跃用户 | 9,895 |
| 购买用户 | 6,692 |
| 浏览次数 | 897,440 |
| 收藏次数 | 28,029 |
| 加购次数 | 56,377 |
| 购买次数 | 19,986 |

数据不包含订单号、金额、支付、退款、物流和商品名称。因此购买次数表示 `behavior_type = 'buy'` 的行为记录数，不等同于订单数；项目不能计算 GMV、客单价、收入或退款率。

## 快速开始

### 1. 前置条件

- Python 3.11+
- Node.js 20+
- MySQL 8.4+
- 可选：阿里云百炼 API Key，用于本地实时 ChatBI

### 2. 配置环境变量

```bash
cp .env.example .env
```

在 `.env` 中填写 MySQL 连接信息；如需启用实时 ChatBI，再填写 `DASHSCOPE_API_KEY`。请勿提交 `.env`、数据库密码或 API Key。

### 3. 准备数据并初始化数据库

从 [阿里云天池淘宝用户购物行为数据集](https://tianchi.aliyun.com/dataset/649) 下载并解压 `UserBehavior.csv`，保存到 `data/raw/UserBehavior.csv`。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r backend/requirements.txt

mysql -u chatbi -p commerce_lens < database/schema.sql

python etl/prepare_behavior_data.py \
  --input data/raw/UserBehavior.csv \
  --output data/processed/UserBehavior_sample_1pct.csv \
  --sample-modulus 100 \
  --sample-remainder 0

python etl/load_mysql.py \
  --input data/processed/UserBehavior_sample_1pct.csv \
  --batch-size 10000

mysql -u chatbi -p commerce_lens < database/refresh_aggregates.sql
```

> 原始数据和处理后的样本均不会提交到 Git 仓库。

### 4. 启动服务

终端一：

```bash
cd backend
../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

终端二：

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 4173
```

- 前端地址：`http://127.0.0.1:4173`
- OpenAPI 文档：`http://127.0.0.1:8000/docs`

## API 概览

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 后端与数据库健康检查 |
| GET | `/api/dataset` | 数据集概览 |
| GET | `/api/overview` | 核心指标 |
| GET | `/api/trends/daily` | 每日行为趋势 |
| GET | `/api/behaviors/distribution` | 行为结构 |
| GET | `/api/trends/hourly` | 24 小时趋势 |
| GET | `/api/categories/top` | 品类排名 |
| GET | `/api/users/summary` | 用户画像概览 |
| POST | `/api/chat` | 智能问数 |

完整请求参数和响应结构请以本地启动后的 OpenAPI 页面为准。

## ChatBI 安全设计

1. 使用受控语义上下文约束模型可查询的数据范围和指标口径。
2. SQLGlot 解析 SQL AST，只允许单条 `SELECT` 或合法的 `WITH ... SELECT`。
3. 校验白名单表、字段、函数、日期范围、危险语法和返回行数。
4. 使用 `chatbi_readonly` 只读账号执行查询，设置 5 秒 MySQL 会话超时。
5. 最大返回 200 行，避免大结果集影响接口稳定性。

## 效果评估

| 指标 | 首轮结果 |
|---|---:|
| 状态识别正确率 | 88.00% |
| SQL 执行成功率 | 85.00% |
| 查询结果正确率 | 85.00% |
| 超范围问题拒绝率 | 100.00% |
| 数据表选择准确率 | 85.00% |
| 平均端到端响应时间 | 5403.401 ms |
| 平均 MySQL 查询时间 | 27.551 ms |

```bash
.venv/bin/python evaluation/run_evaluation.py
```

详细说明见：[标准问题集](evaluation/STANDARD_QUESTIONS.md)、[最新评估报告](evaluation/results/latest.md)、[开发文档](DEVELOPMENT.md)。

## Roadmap

后续迭代计划见：[ROADMAP.md](ROADMAP.md)。欢迎通过 [Issues](https://github.com/zcjxff/ChatBI_project/issues) 提交可复现的问题或改进建议。

如果你希望快速了解项目的演示节奏、技术文章选题和发布文案，可查看：[项目展示素材包](docs/SHOWCASE_KIT.md)。

## 目录结构

```text
backend/       FastAPI 固定分析接口与 ChatBI 链路
database/      表结构与汇总表刷新 SQL
data/          原始数据与处理样本目录（仅保留占位文件）
design-audit/  页面截图
etl/           数据检查、抽样与 MySQL 导入脚本
evaluation/    标准问题、评估程序与报告
frontend/      Vue 3 数据看板与静态演示数据
```

## 数据来源与许可

数据来自阿里云天池的 [User Behavior Data from Taobao for Recommendation](https://tianchi.aliyun.com/dataset/649)，采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 许可。使用或展示本项目时应保留数据来源说明，并遵守非商业和相同方式共享要求。

## 免责声明

本项目为公开数据驱动的独立学习作品。数据字段不支持对真实营收、订单、支付或履约进行业务推断。
