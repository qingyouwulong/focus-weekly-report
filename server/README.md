# 专注周报 · 后端（FastAPI + SQLite + Docker）

当前进度：**里程碑 1 — 骨架跑通**。只有一个健康检查接口，用来验证「小程序 → 后端 → 数据库」这条链路，对应要求里的 R2（自建接口）与 R5（可部署运行）。

---

## 一、用 Docker 启动（推荐，也是 R5 的验收方式）

```powershell
cd D:\小程序期末作业\server
docker compose up -d --build
```

> 如果你的 `docker` 命令找不到，用完整路径：
> `& "C:\Users\ASUS\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe" compose up -d --build`

首次构建要下载 Python 基础镜像和依赖，大约 1–3 分钟；之后启动只要几秒。

**验证**：浏览器打开 <http://127.0.0.1:8000/api/health>，应看到

```json
{"status":"ok","db":true,"version":"0.1.0"}
```

`db: true` 表示 SQLite 也连上了，容器第一次启动会自动在 `server/data/` 下建 `app.db` 和 3 张表。

**接口文档**：<http://127.0.0.1:8000/docs>（FastAPI 自动生成，答辩时可以直接打开证明"接口是真实存在、可调用的"）

**停止**：

```powershell
docker compose down
```

> 注意：`down` 只是删容器，`server/data/app.db` 还在宿主机上，数据不会丢（对应答辩题库 Q27 数据卷）。

---

## 二、不用 Docker 的本地跑法（调试时更快）

```powershell
cd D:\小程序期末作业\server
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

两种方式效果一样，**但答辩演示必须用 Docker 那条**，因为 R5 看的就是容器化部署。

---

## 三、小程序端导入

1. 打开微信开发者工具 → 导入项目 → 目录选 `D:\小程序期末作业\miniprogram`
2. AppID 一栏填你自己的 AppID（`project.config.json` 里现在是占位值 `touristappid`，可以在界面里直接改，也可以改文件里的 `appid` 字段）
3. 首页会自动请求 `/api/health`：
   - 显示「● 已连接」= 整条链路通了
   - 显示「网络连接失败」= 后端没启动，或 8000 端口被占用

> 关键设置：`project.config.json` 里已经写了 `"urlCheck": false`，等价于在详情 → 本地设置里勾选「不校验合法域名」。**没有这一项，模拟器访问 `http://127.0.0.1` 会被拦。**

---

## 四、常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 构建卡在 `pip install` | 网络慢 | Dockerfile 已用清华源，仍慢就重试一次 |
| `/api/health` 打不开 | 容器没起来 | `docker compose logs -f api` 看日志 |
| 端口 8000 被占用 | 别的程序占了 | 改 `docker-compose.yml` 的 `"8000:8000"` 左边那个端口 |
| 小程序报 `request:fail url not in domain list` | 没关域名校验 | 确认 `urlCheck` 为 `false`，或手动勾选 |
| 真机预览连不上 | 真机不允许 http + IP | 演示统一在模拟器做（要求原文是"真机**或**模拟器可访问"） |

---

## 五、目录说明

```
server/
├─ app/
│  ├─ config.py      # 所有可变配置从环境变量读
│  ├─ database.py    # 连接池、会话、建表基类
│  ├─ models.py      # 3 张表：users / records / reports
│  └─ main.py        # 应用入口 + /api/health
├─ Dockerfile
├─ docker-compose.yml
├─ requirements.txt
├─ .env              # 真实密钥放这里，已被 .gitignore 排除
└─ data/             # SQLite 数据文件（自动生成）
```
