# 文献批量处理

上传 PDF 文献，自动调用 DeepSeek API 生成中文结构化摘要（研究目标、实验方法、核心结论）。

## 本地运行

### 1. 安装依赖

```powershell
cd D:\cursor\literature-batch-processor
python -m pip install -r requirements.txt
```

### 2. 配置 API Key（二选一）

**方式 A：直接写在代码里**

打开 `app.py`，修改顶部：

```python
LOCAL_API_KEY = "sk-你的API密钥"
```

**方式 B：使用 secrets 文件**

```powershell
copy .streamlit\secrets.toml.example .streamlit\secrets.toml
```

然后编辑 `.streamlit\secrets.toml`，填入 Key。

### 3. 启动网站

```powershell
streamlit run app.py
```

浏览器会自动打开 `http://localhost:8501`，只有你自己能访问。

---

## 部署上线（获得可分享链接）

推荐使用 [Streamlit Community Cloud](https://share.streamlit.io/)（免费）。

### 1. 把代码上传到 GitHub

1. 注册 [GitHub](https://github.com/) 账号
2. 新建一个仓库，例如 `literature-batch-processor`
3. 把本项目文件夹里的文件上传上去（**不要上传** `.streamlit/secrets.toml`）

### 2. 在 Streamlit Cloud 部署

1. 打开 https://share.streamlit.io/ ，用 GitHub 登录
2. 点击 **New app**
3. 选择你的仓库，主文件填 `app.py`
4. 点击 **Advanced settings** → **Secrets**，填入：

```toml
DEEPSEEK_API_KEY = "sk-你的API密钥"
```

5. 点击 **Deploy**

几分钟后会得到一个链接，例如：

```text
https://literature-batch-processor-用户名.streamlit.app
```

把这个链接发给别人即可使用。

---

## 注意事项

- 公开链接后，所有使用者都会消耗你的 DeepSeek API 额度
- 不要把 API Key 提交到 GitHub 公开仓库
- 扫描版 PDF（图片型）可能无法提取文字，会处理失败
