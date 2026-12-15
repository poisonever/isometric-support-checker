# Isometric Support Checker

一个本机运行的等轴图支吊架清单工具，项目名 `isometric-support-checker`，采用 MIT 许可证。

## 功能与边界

- 预览本地 PDF，从 PDF 内嵌文字中提取 `NC480.537`、`NB600.512C` 等支架编号候选；可选使用本机 Tesseract OCR。
- 每个识别到的编号出现位置保留为一行，图号默认 `BZS`，可编辑并导出 Excel。
- 编号/OCR 只提供候选，不能可靠判断支架属于哪条管线。多管线页面必须沿图面走向人工核对。短粗黑杠是定位线索，不是自动归属结果。
- 未填写支架编号或管线归属、或未勾选确认的行，Excel 状态为“待人工核对”。

## 每台电脑的要求

每台要运行本程序的 Windows、macOS 或 Linux 电脑都需要安装 Python 3.10+。每台电脑第一次启动时，程序会在项目目录创建自己的 `.venv` 并安装 `requirements.txt`；首次安装依赖需要网络连接软件包索引。之后若依赖清单未变，启动器会复用本机虚拟环境，不会每次重复安装。不要在不同操作系统间复制 `.venv`。

## 启动

先将项目目录放到目标电脑，在终端中进入该目录，然后按系统运行：

### Windows PowerShell

```powershell
.\setup-and-run.ps1
```

也可以直接运行共用 Python 启动器：`py -3 run.py`（若没有 `py` 命令则用 `python run.py`）。

### macOS

```bash
python3 run.py
```

### Linux

```bash
python3 run.py
```

启动器检查 Python 版本、创建虚拟环境、安装依赖并启动 Streamlit。创建环境或安装失败会显示错误并停止，不会继续伪装成启动成功。应用仅绑定 `127.0.0.1`，通常在浏览器打开 `http://127.0.0.1:8501`；按 Ctrl+C 停止。

## 可选本地 OCR

PDF 内嵌文字候选不需要额外 OCR 引擎。若要扫描图片页面：

1. 安装 Python OCR 包：Windows 执行 `.venv\Scripts\python.exe -m pip install -r requirements-ocr.txt`；macOS/Linux 执行 `.venv/bin/python -m pip install -r requirements-ocr.txt`。
2. 另行安装系统 Tesseract 引擎：Windows 安装 Tesseract 并将其加入 PATH；macOS 可用 `brew install tesseract`；Debian/Ubuntu 可用 `sudo apt install tesseract-ocr`。
3. 重启应用并点击 OCR 按钮。

OCR 置信度未评估，结果仍只是候选；管线归属始终由使用者人工按图面走向确认。

## 测试

在项目虚拟环境中运行：Windows `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`；macOS/Linux `./.venv/bin/python -m unittest discover -s tests -v`。测试覆盖编号匹配、格式归一化、重复位置保留、启动器 Python 版本与各平台虚拟环境路径，以及 Excel 待核对状态。

## 隐私与网络

图纸处理全程在该电脑本地进行。通过页面选择 PDF 时，浏览器只将文件发送到本机 `127.0.0.1` 上的 Streamlit 进程；源码没有云端 API、第三方传输或远程上传逻辑。Streamlit 使用统计已关闭。只有首次安装依赖（或依赖清单变化需更新时）pip 需要访问软件包索引，处理图纸不需要网络。`.gitignore` 忽略 PDF、Excel、本地虚拟环境和 Python 缓存，请勿提交私有图纸、导出清单或密钥。

## 项目文件

- `run.py`：跨平台环境检查、依赖安装与本机启动。
- `setup-and-run.ps1`：Windows PowerShell 转发脚本。
- `app.py`、`support_labels.py`：界面、PDF/OCR 候选、人工核对与 Excel 导出。
- `tests/`：编号、导出和启动器测试。
- `requirements*.txt`、`.streamlit/config.toml`、`LICENSE`：依赖、本地服务设置和许可证。