# AI Token Monitor

一个基于 Python 的桌面 AI Token 使用监控工具。

AI Token Monitor 可以模拟 AI API 通信，实时获取 Token 使用数据，并进行统计、历史记录保存和费用估算。

---

## 功能

- 🖥️ 桌面 GUI 界面
- 🔌 API 请求模块
- 📊 Token 使用统计
- 💾 历史记录保存
- 💰 使用费用估算
- 🔄 自动刷新数据
- 🧩 模块化项目结构

---

## 项目结构

```
TokenMonitor
│
├── main.py                 # 主程序，负责桌面界面
├── api_client.py           # API通信模块
├── database.py             # 数据保存与统计
├── config.py               # 项目配置
├── fake_ai.py              # 模拟AI服务器
├── requirements.txt        # Python依赖
├── README.md               # 项目说明
│
├── data                    # 数据文件
│   └── token_history.txt
│
└── versions                # 历史版本
    └── main_v0.8.py
```

---

## 环境安装

确保已经安装 Python。

安装项目依赖：

```bash
pip install -r requirements.txt
```

---

## 运行项目

### 1. 启动模拟 AI 服务器

打开终端：

```bash
python fake_ai.py
```

启动成功后会显示：

```
Running on http://127.0.0.1:5000
```

---

### 2. 启动桌面程序

打开另一个终端：

```bash
python main.py
```

程序会打开 Token Monitor 桌面窗口。

---

## 工作流程

```
用户操作
    |
    ↓
main.py
桌面客户端
    |
    ↓
api_client.py
API请求模块
    |
    ↓
fake_ai.py
模拟AI服务器
    |
    ↓
返回Token数据
    |
    ↓
database.py
保存历史记录
```

---

## 技术栈

- Python
- CustomTkinter
- Flask
- Requests
- Matplotlib
- Git

---

## 当前版本

### v1.0

已完成：

- [x] 桌面 Token 监控
- [x] API 模拟通信
- [x] Token 数据保存
- [x] Token 使用统计
- [x] 费用估算
- [x] 项目模块化重构

---

## Roadmap

计划：

- [ ] 接入真实 AI API
- [ ] 支持 OpenAI / Claude / Gemini 等模型
- [ ] Token 实时监控
- [ ] 桌面悬浮组件
- [ ] 半透明窗口
- [ ] 打包 Windows EXE
- [ ] 发布 GitHub Release

---

## 项目目的

通过开发一个 AI Token 监控工具，学习：

- Python 桌面应用开发
- API 通信
- 前后端分离思想
- 数据管理
- 软件工程项目结构

---

## License

MIT License