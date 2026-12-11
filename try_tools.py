from tools import calculator, lookup_product, get_current_datetime

print(calculator("(3 * 1199) * 0.85"))
print(calculator("__import__('os').system('dir')"))   # لازم يرفضها
print(lookup_product("laptop"))
print(lookup_product("P004"))
print(get_current_datetime(3))
from tools import execute_tool
print(execute_tool("calculator", '{"expression": "6 * 7"}'))
print(execute_tool("fly_to_moon", '{}'))