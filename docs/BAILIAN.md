# 阿里云百炼平台集成指南

本文档介绍如何在 Lore Engine 中使用阿里云百炼（Bailian）平台的大语言模型。

## 概述

Lore Engine 现在支持两个 LLM 提供者：
- **Google Gemini**（默认）
- **阿里云百炼**（Alibaba Cloud Bailian/DashScope）

阿里云百炼提供了通义千问（Qwen）系列模型，包括多模态视觉模型，非常适合处理教育内容。

## 安装依赖

### 方法 1: 安装所有依赖

```bash
pip install -e ".[bailian]"
```

### 方法 2: 单独安装 DashScope SDK

```bash
pip install dashscope>=1.24.6
```

## 获取 API Key

1. 访问阿里云百炼控制台：https://dashscope.console.aliyun.com/
2. 注册/登录阿里云账号
3. 在 [API Key 管理页面](https://dashscope.console.aliyun.com/apiKey) 创建 API Key
4. 复制生成的 API Key

## 配置

### 方法 1: 环境变量（推荐）

编辑 `.env` 文件：

```bash
# 使用阿里云百炼
DASHSCOPE_API_KEY_1=your_dashscope_api_key_here
# DASHSCOPE_API_KEY_2=your_second_key  # 可选：多个 key 用于并行处理
```

### 方法 2: 配置文件

创建或编辑 `config.json`：

```json
{
  "llm_provider": "bailian",
  "model_name": "qwen3-vl-plus",
  "text_model_name": "qwen-plus"
}
```

参考示例配置文件：`config.bailian.example.json`

### 方法 3: 命令行参数

```bash
python -m src.main input.pdf --provider bailian --api-key your_key_here
```

## 支持的模型

### 多模态视觉模型（推荐用于 PDF/视频处理）

- `qwen3-vl-plus` - 最新的多模态模型，支持图像和文本理解
- `qwen-vl-plus` - 通义千问视觉语言模型
- `qwen-vl-max` - 更强大的视觉理解能力

### 文本模型（用于纯文本处理）

- `qwen-plus` - 通用文本模型
- `qwen-max` - 更强大的文本理解能力
- `qwen-turbo` - 快速响应的文本模型

## 使用示例

### 基础用法

```bash
# 使用环境变量配置
python -m src.main input.pdf --provider bailian

# 使用配置文件
python -m src.main input.pdf --config config.bailian.example.json

# 指定模型和 API Key
python -m src.main input.pdf \
  --provider bailian \
  --model qwen3-vl-plus \
  --api-key your_key_here
```

### 处理 PDF

```bash
python -m src.main lecture.pdf \
  --provider bailian \
  --model qwen3-vl-plus \
  --pages-per-chunk 5
```

### 处理视频/字幕

```bash
python -m src.main lecture.mp4 \
  --provider bailian \
  --model qwen3-vl-plus \
  --lines-per-chunk 50
```

### 批量处理目录

```bash
python -m src.main /path/to/lectures/ \
  --provider bailian \
  --output /path/to/output/
```

## 并行处理

与 Gemini 类似，阿里云百炼也支持多 API Key 并行处理：

```bash
# .env 文件
DASHSCOPE_API_KEY_1=key1
DASHSCOPE_API_KEY_2=key2
DASHSCOPE_API_KEY_3=key3
```

系统会自动以轮询方式分配 API Key，实现并行处理，提升处理速度。

## 配置参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `llm_provider` | LLM 提供者：`gemini` 或 `bailian` | `gemini` |
| `model_name` | 用于多模态任务的模型 | `qwen3-vl-plus` |
| `text_model_name` | 用于纯文本任务的模型（可选） | 同 `model_name` |
| `temperature` | 生成温度（0-1） | `0.7` |
| `request_interval` | 请求间隔（秒） | `12` |
| `max_retries` | 最大重试次数 | `3` |
| `retry_delay` | 重试延迟（秒） | `20` |

## 费用说明

- 阿里云百炼提供免费额度：DeepSeek-R1 和 DeepSeek-V3 各 100 万 tokens
- Qwen 系列模型有不同的定价，请查看[官方定价页面](https://help.aliyun.com/zh/model-studio/product-overview/billing)
- 建议先使用免费额度测试，然后根据需求选择合适的模型

## 常见问题

### Q: 如何在 Gemini 和 Bailian 之间切换？

A: 有三种方法：
1. 修改 `.env` 文件中的 API Key（使用 `DASHSCOPE_API_KEY` 或 `GEMINI_API_KEY`）
2. 修改 `config.json` 中的 `llm_provider` 字段
3. 使用 `--provider` 命令行参数

### Q: 可以同时安装两个提供者吗？

A: 可以！两个 SDK 可以共存，系统会根据配置自动选择使用哪个。

### Q: Bailian 支持哪些功能？

A: Bailian 支持所有 Lore Engine 的功能：
- PDF 处理
- 视频处理
- 字幕处理
- 多图输入
- 并行处理

### Q: 如何查看当前使用的提供者？

A: 运行时会在日志中显示：
```
INFO: Initialized LLMInteraction with provider: bailian
```

## 技术支持

- [阿里云百炼官方文档](https://help.aliyun.com/zh/model-studio/)
- [DashScope API 文档](https://help.aliyun.com/zh/dashscope/)
- [通义千问 VL 模型文档](https://help.aliyun.com/zh/model-studio/vision)

## 相关资源

- [获取 API Key](https://dashscope.console.aliyun.com/apiKey)
- [模型列表](https://help.aliyun.com/zh/model-studio/)
- [定价说明](https://help.aliyun.com/zh/model-studio/product-overview/billing)
