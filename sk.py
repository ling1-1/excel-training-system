import secrets
secret_key = secrets.token_hex(16)  # 生成长度为 16 的随机字符串
print(secret_key)