# AI Token Monitor

一个基于 Python 的桌面 AI Token 使用监控工具。

## 功能

- 🖥️ 桌面 GUI 界面
- 🔌 API 请求模块
- 📊 Token 使用统计
- 💾 历史记录保存
- 💰 使用费用估算
- 🔄 自动刷新数据

## 项目结构

TokenMonitor
│
├── main.py
├── api_client.py
├── database.py
├── config.py
├── fake_ai.py
├── requirements.txt
│
├── data
│   └── token_history.txt
│
└── versions

## 环境安装

安装依赖：

```bash
pip install -r requirements.txt
运行
启动模拟服务器：
python fake_ai.py
启动桌面程序：
python main.py
技术
Python
CustomTkinter
Flask
Requests
Matplotlib
Roadmap

桌面 Token 监控

API 模拟通信

数据保存

接入真实 AI API

打包 exe

GitHub 发布

---

## 第二步：创建 .gitignore

为什么？

因为：

```text
token_history.txt
是你的个人数据。
不应该上传 GitHub。
新建：
.gitignore
写：
data/token_history.txt
__pycache__/
*.pyc
作用：
告诉 Git：
不要上传这些。