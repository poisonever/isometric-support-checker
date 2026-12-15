# Isometric Support Checker
一个本地运行的等轴图支吊架清单工具（MIT）。

## 功能与边界
- 预览本地 PDF，从内嵌文字提取 NC480.537、NB600.512C 等编号候选；可选本机 Tesseract OCR。
- 每个支架一行，图号默认 BZS，可编辑并导出 Excel。
- 未填写编号或管线归属、或未勾选确认的行，导出标为“待人工核对”。
- 编号/OCR 只提供候选，不能可靠判断支架属于哪条管线。多管线页面必须沿图面走向人工核对。短粗黑杠是定位线索，不是自动归属结果。

## Windows 启动
需要 Python 3.10+，确保 py 或 python 在 PATH。PowerShell 进入项目目录后运行：

```powershell
.\setup-and-run.ps1
```

脚本创建 .venv、检查 Python 版本、安装依赖并启动 Streamlit；安装错误会显示并停止。服务仅绑定 127.0.0.1，按 Ctrl+C 停止。已有虚拟环境可运行 python -m pip install -r requirements.txt，再运行 python -m streamlit run .\app.py --server.address 127.0.0.1。
## OCR 与测试
OCR 需要 python -m pip install -r requirements-ocr.txt，以及单独安装 Windows Tesseract OCR 引擎并将 tesseract.exe 加入 PATH。OCR 置信度不评估，结果仍需人工核验。

测试命令：.\.venv\Scripts\python.exe -m unittest discover -s tests -v

## 隐私
源码不含云端 API、第三方传输或远程上传逻辑。通过本机界面选择 PDF 后，数据仅由浏览器发送到绑定 127.0.0.1 的本地 Streamlit 进程处理；Excel 在内存中生成。Streamlit 统计已关闭，处理图纸不需要网络。pip 首次安装依赖时会访问软件包索引。gitignore 忽略 PDF、Excel、本地虚拟环境和缓存文件。请勿提交私有图纸、导出清单或密钥。
## 项目文件
- app.py：Streamlit 页面、PDF 预览和本地 OCR。
- support_labels.py：编号匹配、核对状态和 Excel 导出。
- tests/test_support_labels.py：匹配规则、去重和导出状态测试。
- setup-and-run.ps1：Windows 虚拟环境创建、依赖安装与启动。
- requirements.txt / requirements-ocr.txt：基础和可选 OCR 依赖。
- LICENSE：MIT。