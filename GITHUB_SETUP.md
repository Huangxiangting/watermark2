# GitHub 设置指南

由于我们无法直接访问您的GitHub账户，您需要手动完成以下步骤将代码推送到远程仓库。

## 步骤1：确保已安装Git

如果您的电脑上还没有安装Git，请从[Git官网](https://git-scm.com/downloads)下载并安装。

## 步骤2：配置Git用户信息

打开命令提示符（CMD）或PowerShell，运行以下命令配置您的Git用户信息：

```bash
# 替换为您的GitHub用户名
git config --global user.name "您的用户名"

# 替换为您的GitHub邮箱
git config --global user.email "您的邮箱"
```

## 步骤3：推送代码到GitHub

在命令提示符或PowerShell中，导航到项目目录并运行以下命令：

```bash
# 导航到项目目录
cd d:\Files\NJU\graduate1\AI-software\homework\watermark2

# 推送代码到GitHub
git push -u origin master
```

## 步骤4：创建更多符合Conventional标准的提交（可选）

为了满足需求中的"符合GitHub conventional标准的多次commit"，您可以在进行项目修改时使用以下格式的提交消息：

```
<type>: <description>

[optional body]

[optional footer(s)]
```

其中，`<type>`可以是以下值之一：
- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更改
- `style`: 不影响代码含义的更改（空白、格式等）
- `refactor`: 既不修复bug也不添加功能的代码更改
- `perf`: 提高性能的代码更改
- `test`: 添加缺失的测试或更正现有测试
- `build`: 影响构建系统或外部依赖的更改
- `ci`: 更改CI配置文件和脚本
- `chore`: 其他不修改src或测试文件的更改
- `revert`: 撤销先前的提交

例如：
```
feat: 添加图片水印功能
fix: 修复文本水印透明度调节问题
docs: 更新README中的使用说明
```

## 步骤5：构建可执行文件

完成代码推送后，您可以使用提供的`build_exe.py`脚本将项目打包成Windows可执行文件：

```bash
# 安装依赖（如果尚未安装）
pip install -r requirements.txt

# 运行构建脚本
python build_exe.py
```

构建成功后，可执行文件将位于`release`目录中。

## 提示

如果在推送过程中遇到权限问题，您可能需要：
1. 在GitHub上生成个人访问令牌（PAT）
2. 使用令牌作为密码进行认证

有关如何生成个人访问令牌的详细说明，请参阅[GitHub文档](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token)。