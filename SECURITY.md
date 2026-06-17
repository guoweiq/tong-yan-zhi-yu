# 安全说明

## 数据安全

"童言稚语播放器" 采用本地数据存储，所有用户数据（幼儿档案、学习记录、照片等）均保存在本地 SQLite 数据库中，不上传至任何服务器。

## 安全防护

- 密码使用 SHA-256 哈希 + 盐值保护
- 敏感数据使用 Fernet 对称加密存储
- CSRF Token 防护所有表单提交
- SQL 注入防护（表名白名单 + 参数化查询）
- 路径遍历防护
- 审计日志记录所有安全事件

## 环境变量

建议设置环境变量 `TONGYAN_SALT` 覆盖默认密码盐值：

```bash
# Windows PowerShell
$env:TONGYAN_SALT = "your-secure-salt-string"

# Linux/macOS
export TONGYAN_SALT="your-secure-salt-string"
```

## 报告漏洞

如发现安全漏洞，请联系项目维护者。
