import threading

n: int = 10 # 출력할 피보나치 수열의 총 개수
current_term: int = 0 # 현재 출력 순서
a: int = 0
b: int = 1

cond = threading.Condition()

def print_fib(thread_id: int):
    global a, b, current_term
    
    while True:
        with cond:
            if current_term >= n:
                cond.notify_all()
                break
            
            # thread1 짝수, thread2 홀수 
            if current_term % 2 != thread_id:
                cond.wait()
                continue
            
            print(f"Thread {thread_id + 1}: {a}")
            a, b = b, a + b
            current_term += 1
            
            cond.notify_all()

print("수행할 피보나치 수열을 입력하세요:",end = " ")
n = int(input())

t1 = threading.Thread(target=print_fib, args=(0,))
t2 = threading.Thread(target=print_fib, args=(1,))

t1.start()
t2.start()

t1.join()
t2.join()