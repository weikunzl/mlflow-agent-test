## 算法服务脚手架说明

本项目提供一个基于 FastAPI 的算法服务脚手架，集成：

- **uv 管理依赖**，通过内部 Nexus 源安装并锁定依赖版本
- **GPU 友好的 Docker 镜像**（CUDA + cuDNN）
- **Kubernetes 资源清单**（CPU / GPU / 内存资源）
- **统一异常处理** 与 API 错误返回格式
- **基础单元测试** 与构建、运行、测试脚本

目录结构简要：

- `pyproject.toml`：项目与依赖定义（由 uv 管理）
- `src/app/`：业务代码
  - `config.py`：环境配置（local/test/prod）
  - `exceptions.py`：统一异常/错误返回
  - `main.py`：FastAPI 入口
- `tests/`：pytest 单元测试
- `scripts/`：构建、运行、测试脚本
- `k8s/`：Kubernetes 部署与配置
- `Dockerfile`：容器构建文件

---

## 依赖管理（uv + Nexus）

本项目使用 [uv](https://astral.sh/uv/) 管理 Python 依赖和锁定版本。

`pyproject.toml` 中已经配置：

- 指定 Python 版本：`>=3.11,<3.12`
- 指定深度学习栈版本：`torch` / `tensorflow` / `jax` 等
- `tool.uv.index-url` 指向内部 Nexus：

```toml
[tool.uv]
index-url = "http://nexus.xx.com/repository/pypi/simple"
```

### 本地环境准备

1. 安装 uv（参考官方文档或脚本）：

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. 同步依赖（会生成锁文件并创建虚拟环境）：

```bash
cd python-demo
uv sync
```

3. 激活并运行服务（开发模式）：

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8080
```

服务启动后：

- 健康检查：`GET http://localhost:8080/health`
- Demo 推理：`GET http://localhost:8080/demo-infer?x=1.5`

---

## 环境配置（local / test / prod）

配置通过 `pydantic-settings` 和环境变量管理，前缀为 `APP_`：

- `APP_APP_ENV`：`local` / `test` / `prod`
- `APP_DEPENDENCY_SERVICE_BASE_URL`：下游依赖服务地址
- `APP_MODEL_STORE_URL`：模型仓库/特征仓库地址

可在项目根目录增加 `.env`（仅本地开发使用）：

```env
APP_APP_ENV=local
APP_DEPENDENCY_SERVICE_BASE_URL=http://localhost:8001
APP_MODEL_STORE_URL=http://localhost:9000
```

在 Docker / K8s 中通过环境变量覆盖即可实现多环境配置。

---

## Docker 构建与运行

### 1. 构建镜像

使用封装好的脚本（可通过环境变量覆盖镜像名与标签）：

```bash
chmod +x scripts/*.sh

IMAGE_NAME=algo-service IMAGE_TAG=0.1.0 ./scripts/build.sh
```

脚本内部会执行：

- 使用 `nvcr.io/nvidia/cuda:<CUDA_VERSION>-cudnn9-devel-ubuntu22.04` 作为基础镜像
- 安装 uv
- 从内部 Nexus 拉取依赖
- 构建最终运行镜像

如需调整 CUDA / cuDNN 版本，可修改脚本或直接用 `docker build`：

```bash
docker build \
  --build-arg PYTHON_VERSION=3.11 \
  --build-arg CUDA_VERSION=12.1.0 \
  --build-arg CUDNN_VERSION=9.1.0 \
  -t algo-service:0.1.0 .
```

### 2. 运行容器

通过脚本运行，并注入环境变量：

```bash
IMAGE_NAME=algo-service IMAGE_TAG=0.1.0 \
APP_ENVIRONMENT=test \
DEPENDENCY_BASE_URL=http://dependency-service.test.svc.cluster.local \
MODEL_STORE_URL=http://model-store.test.svc.cluster.local \
./scripts/run.sh
```

容器中最终会设置：

- `APP_APP_ENV`
- `APP_DEPENDENCY_SERVICE_BASE_URL`
- `APP_MODEL_STORE_URL`

服务端口映射为：`localhost:8080 -> container:8080`。

---

## Kubernetes 部署

K8s 相关文件在 `k8s/` 目录中：

- `configmap.yaml`：管理环境与依赖服务地址
- `deployment.yaml`：Deployment（含 CPU / GPU / 内存 requests/limits）

### 1. 配置 ConfigMap

根据目标环境修改 `k8s/configmap.yaml`：

```yaml
data:
  app_env: "prod"
  dependency_service_base_url: "http://dependency-service.prod.svc.cluster.local"
  model_store_url: "http://model-store.prod.svc.cluster.local"
```

应用 ConfigMap：

```bash
kubectl apply -f k8s/configmap.yaml
```

### 2. 部署 Deployment

`k8s/deployment.yaml` 中已经示例了 GPU 资源配置（可按需调整）：

- `resources.requests.cpu/memory/nvidia.com/gpu`
- `resources.limits.cpu/memory/nvidia.com/gpu`

同时，从 ConfigMap 注入环境变量：

- `APP_APP_ENV`
- `APP_DEPENDENCY_SERVICE_BASE_URL`
- `APP_MODEL_STORE_URL`

部署：

```bash
kubectl apply -f k8s/deployment.yaml
```

如需暴露服务，可自行增加 `Service` / `Ingress` 等资源清单并纳入版本管理。

---

## 统一异常与接口返回

异常相关代码位于：

- `src/app/exceptions.py`
- 在 `src/app/main.py` 中注册到 FastAPI 应用。

约定错误返回格式：

```json
{
  "code": "<ERROR_CODE>",
  "message": "<错误描述>",
  "details": { "key": "value" }
}
```

业务代码中只需抛出 `AppException` 即可触发统一错误处理：

```python
from app.exceptions import AppException

if x < 0:
    raise AppException(
        code="INVALID_INPUT",
        message="x must be non-negative",
        http_status=422,
        details={"x": x},
    )
```

未捕获异常会统一返回 `INTERNAL_ERROR`，避免泄露内部堆栈。

---

## 单元测试

测试使用 `pytest`，示例在 `tests/test_demo.py`：

- `/health` 正常返回
- `/demo-infer` 成功场景
- `/demo-infer` 非法输入触发统一异常

运行测试：

```bash
./scripts/test.sh
```

或直接使用 uv：

```bash
uv run pytest
```

---

## 后续扩展建议

- 在 `src/app/main.py` 中增加实际的推理路由，接入 torch / TensorFlow / JAX 模型
- 为不同环境（local/test/prod）拆分或模板化 K8s 清单（如使用 Kustomize/Helm）
- 扩展错误码规范（如 `MODEL_NOT_READY`、`DOWNSTREAM_ERROR` 等），统一文档化
- 在 CI/CD 中接入 `scripts/build.sh` / `scripts/test.sh`，实现自动化构建与验证

