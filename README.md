任务管理接口服务   

一套可直接上线生产的任务管理 REST 风格接口，功能完善。
功能特性
完整增删改查 CRUD：任务创建、查询、更新、删除全操作
任务状态管理：任务支持三种状态：待办 todo、进行中 in_progress、已完成 done
接口限流：可配置限流规则，保护接口防刷
完整日志体系：记录请求日志与异常日志，方便监控排查
入参严格校验：强数据校验，报错信息清晰易懂
自动接口文档：内置 Swagger/OpenAPI 在线接口文档

本地开发环境

# 拉取代码仓库
git clone https://github.com/957-zjq/task-manager-api

服务启动后访问地址：http://localhost:8000

全部接口地址
健康检查
GET /health：服务健康检测接口
任务相关接口
GET /api/tasks/：查询全部任务列表
POST /api/tasks/：新建任务
GET /api/tasks/{id}：根据任务 ID 查询单条任务
PUT /api/tasks/{id}：完整更新任务全部信息
DELETE /api/tasks/{id}：删除指定任务
PATCH /api/tasks/{id}/status：仅修改任务状态

任务数据结构示例
{
  "id": "唯一UUID字符串",
  "title": "任务标题",
  "description": "任务描述内容",
  "status": "todo（待办） | in_progress（进行中） | done（已完成）",
  "created_at": "2026-01-01T00:00:00Z 创建时间",
  "updated_at": "2026-01-01T00:00:00Z 更新时间"
}

Docker 容器部署
# 构建镜像
docker build -t task-manager-api .

Kubernetes 容器编排部署
# 部署到本地Minikube集群
jenkins+gitlab cicd流水线部署到k8s集群

Git 代码分支规范
本项目采用主干开发模式（Git Flow）
main 主干分支：稳定、可直接上线生产的代码
feature/* 功能分支：开发新需求专用分支
提交注释规范
feat：新增业务功能
fix：修复程序 bug
docs：仅修改文档说明
test：新增 / 修改测试代码
refactor：代码重构，不改动功能逻辑
chore：构建脚本、工具链等无关业务代码修改
示例提交注释：feat: complete homework submission
开源协议
MIT 开源协议，详情查看项目内 LICENSE 文件








