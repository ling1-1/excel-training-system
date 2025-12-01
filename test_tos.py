# 测试TOS连接
python -c "
from tos import TosClientV2
client = TosClientV2(
    'AKLTM2Y2ZTZjZDY1NzY0NDRkYWE3ZWY5NzA0OTYyMDNjNDU',
    'TVdVd05qUXlZVFk1Wm1JNU5EQmlaVGhsT0Rkak5EVXhZamRtWlRjek5EYw==',
    'tos-cn-beijing.volces.com',
    'cn-beijing'
)
print('TOS连接成功')
"