# 社区便民服务

教材印刷第144页图5.5的九个主菜单映射为首页分类，交通服务保留航空、铁路和长途车分组，常用电话保留次级目录。网页扩展注册、预约、公告、履约和反馈；所有窗口服务、联系方式字段和容量均为本机实验样本。

## 本地运行

在本目录创建环境并初始化，仅使用本机回环地址。若沿用课程现有 .venv，可在其激活后直接从导出 PORTAL_SECRET 这一步开始。

```sh
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements-test.txt
export PORTAL_SECRET="$(python -c 'import secrets;print(secrets.token_hex(32))')"
flask --app portal init-db
flask --app portal run --port 5050
```

打开 http://127.0.0.1:5050/。先注册一个用户，再在另一终端用同一环境和数据库执行 `flask --app portal make-admin 用户名` 授予该用户管理员权限。启动服务时重复使用同一密钥以保留会话。默认库位于 instance/portal.sqlite。可用 PORTAL_DB 指定 SQLAlchemy URI；初始化命令可重复执行。database.sql 是从最终 SQLite 元数据导出的表结构与演示目录，可导入一个空库。

## 目录

portal/rules.py 定义无数据库依赖的预约优先级和关键词上限。operations.py 负责写事务。models.py 定义六类实体，data.py 保存教材目录映射，forms.py 校验请求，web.py 暴露居民和管理端路由，templates 与 static 提供界面。tests 是可重复运行的单元与集成测试，lab 是隔离测试夹具和浏览器、接口、负载实验入口。Git 历史按增量保留实现、测试和重构。

## 复现实验

```sh
mkdir -p results
python -m pytest -q --cov=portal --cov-branch --cov-report=term-missing
python -m lab.interfaces results
python -m lab.contention results
python -m lab.measure results
python -m lab.browser results
```

浏览器实验可通过 CHROME_BIN、EDGE_BIN、FIREFOX_BIN 和同前缀的 _DRIVER 环境变量指定二进制。省略时 Selenium 会使用已安装的浏览器及 Selenium Manager。测试服务绑定到随机的 127.0.0.1 端口，每次创建临时 SQLite 文件。负载在已登录夹具上测量，每个用户提交一次预约并持续搜索；驱动不连接外部服务。浏览器会产生交互截图、实际 HTTP 记录与用例 JSON。历史失败记录与最终运行数据在报告随附的 evidence 中。

## 接口约定

服务 ID 与场次 ID 是独立外键。提交预约包含 slot、note、csrf_token；仅接受当前服务下的场次。成功 POST 返回 302，读取目标页为 200。非法输入 422，令牌无效 400，未登录访问受限页转登录，角色或归属不符 403，资源不存在 404，容量或状态冲突 409。状态按 reserved → completed 转换，每条已核销预约允许本人评价一次。

## 补充增量：服务项目维护

管理员在后台可新增、编辑和删除没有关联场次的服务项目；存在场次时删除返回 409，以保护预约关联。普通用户不能进入管理入口。表单沿用 CSRF 和输入校验，重复服务名称返回 409。

验证：在项目目录执行 `python -m pytest -q tests/test_supplement.py` 检查服务维护与检索输入，再执行 `python -m pytest -q` 运行完整回归。检索补充用例将 SQL 注入样式字符串作为普通搜索内容，并检查脚本标记转义；这只验证所列入口和载荷。

## 数据库与办理流程

User 保存身份资料。Service 下的每个 Slot 独立保存时段与容量，Booking 的用户与场次组合唯一。Review 通过唯一的预约外键关联已办理记录，Notice 独立存储。服务维护入口编辑目录资料，已有场次可调整容量；新增目录项目需另有场次才能接受预约。

并发争抢实验使用五个独立用户会话及同一临时 SQLite 库，同时申请容量为一的场次。检查各请求状态并核对唯一成功者与数据库记录归属，原始观测写入 contention.json。
