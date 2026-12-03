---
name: gen-compile-commands
description: 为任意项目生成或修复 compile_commands.json（clangd/IDE 编译数据库）。识别 Bazel / CMake / Meson / Ninja / Make / 裸源码树的正确生成方式，处理离线 bazelisk、沙箱 output_user_root、内网 registry 代理 407 等失败场景，并在构建系统不可用时按源码树合成合法数据库。用户说"生成 compile_commands.json"、"配置 clangd"、"compile database"、"编译数据库"时使用。
metadata: {"tags":["C/C++","构建","clangd"],"version":"1.0.0"}
---

# 生成 compile_commands.json

## 铁律

- 产出必须是**合法 JSON**且每条命令可执行；不要用"已生成"掩盖失败。
- 优先用构建系统原生能力；原生失败才回退到源码树合成，并在最终回复中说明降级原因。
- 不伪造路径：外部依赖没落地就不要写不存在的 `-I`，平台不兼容如实报告。
- 生成后必须校验：`json.load` 通过、条目数 == 源文件数、路径存在、抽样 1 条 `-fsyntax-only`。
- 临时产物（bazel server、`.bazel_user_root`、`aquery.json`）用完清理。

## 1. 识别构建系统

```bash
ls -a
find . -maxdepth 2 \( -name CMakeLists.txt -o -name BUILD -o -name BUILD.bazel \
  -o -name MODULE.bazel -o -name WORKSPACE -o -name meson.build \
  -o -name Makefile -o -name configure -o -name SConstruct -o -name build.ninja \) 2>/dev/null
```

| 标志 | 生成方式 |
|---|---|
| `CMakeLists.txt` | `cmake -S . -B build -DCMAKE_EXPORT_COMPILE_COMMANDS=ON`，再把 `build/compile_commands.json` 拷到根目录或软链 |
| `meson.build` | `meson setup build` → 自带 `build/compile_commands.json` |
| `build.ninja` | `ninja -C build -t compdb cxx cc > compile_commands.json` |
| `Makefile` | 首选 `bear -- make`（或 `compiledb make`）；两者都没装时才回退 |
| `MODULE.bazel` + `BUILD` | 见第 2 节 |
| 只有源码 | 见第 4 节合成 |

## 2. Bazel 项目

三条路，按可行性依次尝试：

1. **hedron_compile_commands**（最准，但需能拉外部仓库）
   ```bash
   bazel run @hedron_compile_commands//:refresh_all
   ```
   仓库没有该依赖时需先 `bazel_dep`，内网 registry 往往没有，不必强求。

2. **`aquery` 提取 CppCompile**（推荐，无需改 BUILD）
   ```bash
   bazel aquery 'mnemonic("CppCompile", //path/to:target)' --output=jsonproto > /tmp/aquery.json
   python3 <skill>/scripts/aquery_to_compile_commands.py /tmp/aquery.json compile_commands.json \
     --directory "$(bazel info execution_root)"
   ```
   无 target 时用 `//...`；`aquery` 的 `directory` 是 execution_root，参数里的路径都相对它。

3. **源码树合成**（第 4 节），仅当分析阶段就跑不通时使用。

## 3. Bazel 环境坑（本项目实测）

- **bazelisk 解析不到版本**（离线 / GCS 403）：
  `bazel --version` 报 `could not resolve the version 'latest'`。
  → 用已安装的真实二进制，例如 `$(brew --prefix bazel@7)/bin/bazel`；
  或 `USE_BAZEL_VERSION=7.7.3 bazel ...`，或在仓库放 `.bazelversion`。
- **沙箱禁止写 `/var/tmp`**：`FATAL: mkdir('/var/tmp/_bazel_$USER'): Operation not permitted`。
  → 把输出根放进仓库：`--output_user_root="$PWD/.bazel_user_root"`。
  收尾：`bazel --output_user_root=... shutdown && rm -rf .bazel_user_root`。
- **内网 registry 代理 407**：
  `Error accessing registry https://pkg.<corp>/...: Proxy returns "HTTP/1.1 407 Proxy Authentication Required"`。
  说明外部依赖（abseil/boost/glog/protobuf 等）拿不到，`aquery` 在 **analysis 阶段**就失败。
  → 不要反复重试、不要 fork registry；直接走第 4 节，并在回复里写明"外部依赖未解析"。
- **`--output_user_root` 必须在 `info`/`aquery` 前**，放在子命令后无效。

## 4. 回退：从源码树合成

原则：只收录项目自有源码，排除 vendored/生成物；`directory` 取源文件所属构建根；用 `arguments` 数组而不是 `command` 字符串。

```bash
python3 <skill>/scripts/synth_from_sources.py \
  --root . --out compile_commands.json \
  --include-dir . --include-dir deps/util \
  --cxxflag=-std=gnu++17 --cxxflag=-DDEBUG
```

推导规则：
- 引号包含的相对路径（`"../foo.hpp"`、`"detail/x.h"`）由编译器按**所在文件目录**解析，无需额外 `-I`。
- 仓库根风格包含（`"deps/util/x.h"`）需要 `-I<root>`。
- 编译器/标准/宏从现有 Makefile、`.bazelrc`、CMakeLists 读取，不要凭空编造。
- `-o` 指向 `build/obj/<扁平化路径>.o`，只为让命令完整，clangd 不依赖它。

## 5. 平台与依赖差异

- Linux-only 头（`<error.h>`、`<endian.h>`、`<arpa/inet.h>` 部分符号）在 macOS 缺失：
  clangd 仍会跳转/补全，但会报错。**不要改源码迁就本机**，在交付说明里点明。
- 外部依赖没下载：`#include "absl/..."`、`"boost/..."` 无法解析。如实标注"需要内网依赖后才能完整解析"。
- 交叉编译/远程构建：条目应描述目标环境，不能为了本机变绿而改 `-std`/去掉宏。

## 6. 校验与交付

```bash
python3 - <<'PY'
import json,collections
d=json.load(open('compile_commands.json'))
print('entries:',len(d))
dup=[f for f,c in collections.Counter(e['file'] for e in d).items() if c>1]
print('duplicates:',dup)
PY
```

抽查一条：把该条 `arguments` 里的 `-c` 后文件换成 `-fsyntax-only` 直接跑，确认不是命令拼错。

最终回复包含四项：**生成方式**（原生/合成）、**覆盖范围**（源文件数与目标）、**已知限制**（缺失依赖、平台头）、**重新生成命令**。

## 脚本

- `scripts/aquery_to_compile_commands.py`：`bazel aquery --output=jsonproto` → 编译数据库。
- `scripts/synth_from_sources.py`：按源码树合成，支持 include/flag/排除规则。
