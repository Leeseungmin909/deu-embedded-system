n:int = 0

def fibonacci(n: int):
    a:int = 0
    b:int = 0

    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b

print("수행할 피보나치 수열을 입력하세요:",end = " ")
n = int(input())

for num in fibonacci(n):
    print(num)