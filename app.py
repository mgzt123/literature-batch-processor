import io
import zipfile

import requests
import streamlit as st
from pypdf import PdfReader

# 本地运行时在此填写 API Key；部署到 Streamlit Cloud 时在平台 Secrets 中配置
LOCAL_API_KEY = ""

API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-v4-pro"
MAX_TEXT_LENGTH = 4000

SYSTEM_PROMPT = """你是一位材料科学领域的文献分析专家。请严格基于用户提供的文献内容，输出中文结构化摘要。

规则：
- 如果原文缺少某部分信息，请标注“原文未提及”。
- 不要添加原文没有的内容。
- 输出格式必须严格如下：

【研究目标】
（一句话概括）

【实验方法】
- 要点1
- 要点2
（最多3个要点）

【核心结论】
（1-2句话）"""


def get_api_key() -> str:
    try:
        return st.secrets["DEEPSEEK_API_KEY"]
    except (KeyError, FileNotFoundError):
        return LOCAL_API_KEY


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text
    return text[:MAX_TEXT_LENGTH]


def get_summary(api_key: str, text: str) -> str:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    data = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"文献内容：\n{text}"},
        ],
        "temperature": 0.2,
        "max_tokens": 1500,
    }
    response = requests.post(API_URL, headers=headers, json=data, timeout=120)
    response.raise_for_status()
    result = response.json()
    return result["choices"][0]["message"]["content"]


def build_zip(results: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, summary in results.items():
            base_name = filename.rsplit(".", 1)[0]
            zf.writestr(f"summary_{base_name}.txt", summary)
    buffer.seek(0)
    return buffer.getvalue()


st.set_page_config(
    page_title="文献批量处理",
    page_icon="📄",
    layout="centered",
)

st.title("文献批量处理")
st.caption("上传 PDF 文献，自动生成中文结构化摘要")

api_key = get_api_key()
if not api_key:
    st.error(
        "未配置 API Key。本地请在 app.py 顶部填写 LOCAL_API_KEY；"
        "线上部署请在 Streamlit Cloud 的 Secrets 中添加 DEEPSEEK_API_KEY。"
    )
    st.stop()

uploaded_files = st.file_uploader(
    "选择 PDF 文件（可多选）",
    type=["pdf"],
    accept_multiple_files=True,
)

if not uploaded_files:
    st.info("请先上传至少一个 PDF 文件。")
    st.stop()

st.write(f"已选择 **{len(uploaded_files)}** 个文件")

if st.button("开始批量处理", type="primary", use_container_width=True):
    progress = st.progress(0, text="准备处理...")
    results: dict[str, str] = {}
    failed: list[str] = []

    for index, uploaded_file in enumerate(uploaded_files):
        filename = uploaded_file.name
        progress.progress(
            index / len(uploaded_files),
            text=f"正在处理 {index + 1}/{len(uploaded_files)}：{filename}",
        )

        try:
            text = extract_text_from_pdf(uploaded_file.getvalue())
            if not text.strip():
                failed.append(f"{filename}（无法提取文字，可能是扫描件）")
                continue

            summary = get_summary(api_key, text)
            results[filename] = summary
        except Exception as exc:
            failed.append(f"{filename}（{exc}）")

    progress.progress(1.0, text="处理完成")
    st.session_state["results"] = results
    st.session_state["failed"] = failed

results = st.session_state.get("results", {})
failed = st.session_state.get("failed", [])

if results:
    st.success(f"成功处理 {len(results)} 篇文献")
    for filename, summary in results.items():
        with st.expander(f"📄 {filename}", expanded=len(results) == 1):
            st.markdown(summary)
            st.download_button(
                label=f"下载 {filename} 的摘要",
                data=summary,
                file_name=f"summary_{filename.rsplit('.', 1)[0]}.txt",
                mime="text/plain",
                key=f"download_{filename}",
            )

    st.download_button(
        label="打包下载全部摘要（ZIP）",
        data=build_zip(results),
        file_name="文献摘要汇总.zip",
        mime="application/zip",
        use_container_width=True,
        key="download_zip",
    )

if failed:
    st.warning(f"有 {len(failed)} 个文件处理失败：")
    for item in failed:
        st.write(f"- {item}")
