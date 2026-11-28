# HSR货币战争 幻月游戏 · 愿力计算器

中文 ｜ [English](README.en.md)

一个用 PyQt6 写的小工具，用来规划活动进度：记录每关通关获得的愿力，并实时判断剩下的关卡是否还够达成 900 愿力目标。

## 功能

- **中英文切换**：右上角 `EN` / `中` 按钮即时切换界面语言，按钮、判定文案、建议列表都会跟着变；默认中文，选择会记住，下次启动沿用——写在与程序同目录的 `settings.ini` 里（源码运行时就是项目根目录），不碰注册表，整个文件夹可以绿色拷贝
- **状态栏**：当前关卡、羁绊人数、下一个愿力小目标、绯英加成等级；右侧是 `重置` 和语言切换
- **愿力值**：大号输入框显示，可直接手动修改；右侧同步显示「通关」「完美通关」的单次收益
- **关卡操作**：`通关` / `完美通关` 计分并进入下一关，`上一关` 按历史记录撤销（扣回愿力并删除记录）；到达最后一关后通关按钮自动禁用；`重置` 一键回到初始状态（愿力、关卡、羁绊人数、绯英等级与历史全部清空）
- **判定**：
  - `有希望`（绿）/ `没戏了`（红）：从当前关卡起，若所有关卡都按最高收益（满羁绊 + 满绯英）通关，能否达到目标
  - 最迟需要在哪一关拿到满羁绊（分别按「全满」和「当前绯英等级」两种口径给出）
  - 当前绯英等级是否可行，以及达成目标所需的最低绯英等级
- **建议面板**：左下角「建议」按钮在窗口左侧弹出面板，列出使用建议
- **历史记录**：右下角「历史记录」按钮在窗口右侧弹出面板，逐条列出关卡与获得的愿力；旁边的图钉按钮可让窗口保持在前台（选中时高亮）

## 规则参数

所有数值都集中在 `logic.py` 顶部的常量里，改数值即可，无需动界面代码。

| 项目 | 取值 |
| --- | --- |
| 目标愿力 | 900 |
| 愿力小目标 | 18 / 36 / 80 / 120 / 160 / 210 / 270 / 420 / 660 / 900 |
| 关卡 | 1-1 至 1-9（跳过 1-5）、2-1 至 2-7（跳过 2-3）、3-1 至 3-6（跳过 3-3），共 19 关 |
| 羁绊人数 → 通关愿力 | 1、2：0；3、4：3；5、6：10；7、8：20；9：60 |
| 绯英加成 | Lv.1 至 Lv.4 额外 +1 / +2 / +4 / +6 |

计分方式：`通关 = 羁绊分数 + 绯英加成`，`完美通关 = 羁绊分数 × 2 + 绯英加成`（绯英加成为固定值，不参与翻倍）。

## 从源码运行

需要 Python 3.10+（用到了 `int | None` 这类类型语法）和 PyQt6。

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows；macOS / Linux 用 source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## 测试

`logic.py` 不依赖 Qt，测试不需要图形环境：

```bash
python -m unittest
```

覆盖计分规则、历史撤销、判定与最低绯英等级，以及 i18n 的键完整性和语言切换。

## 从源码构建 exe

在 Windows 上，从干净仓库到可分发 exe 的完整步骤：

```bash
# 1. 虚拟环境 + 运行依赖
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. 确认源码能跑
python main.py

# 3. 安装打包工具并打包
pip install pyinstaller
python -m PyInstaller --noconfirm --clean HsrCwPwCalculator.spec
```

产物是单文件 `dist/HsrCwPwCalculator.exe`（约 35 MB，不带控制台窗口），发布时只需拷这一个文件。

几点说明：

- exe 图标取自 `Icon.ico`，运行时的窗口图标取自打包进包内的 `Icon.png`（`main.py` 通过 `sys._MEIPASS` 定位）
- 单文件版启动时会先解包到临时目录，首次显示窗口约 1 秒；想要秒开可以把 spec 改成目录版（`EXE` + `COLLECT` 结构）
- `build/` 和 `dist/` 已在 `.gitignore` 中忽略，不会误提交
- 在 macOS / Linux 上 spec 的 `icon=` 参数会被忽略，产物是没有扩展名的可执行文件

## 项目结构

```
main.py                入口：创建 QApplication 与主窗口，加载应用图标
ui.py                  PyQt6 界面，全部 Qt 依赖都在这里
logic.py               纯逻辑与数据（规则常量、GameState、判定计算），不依赖 Qt
i18n.py                中英文文案与语言切换
test_logic.py          逻辑测试
test_i18n.py           文案测试
Icon.png               应用图标（运行时）
Icon.ico               应用图标（exe 用，由 PNG 生成）
HsrCwPwCalculator.spec PyInstaller 打包配置（单文件版）
```

`logic.GameState` 采用订阅通知：任何一次按键或输入修改状态后，会回调 `subscribe()` 注册的函数，界面据此重绘，保证所有显示内容同步更新。

## License

[MIT](LICENSE)
