def sum(num):
    data = [1, 3, 7, 9, 1, 3, 7, 9, 1, 3]
    cnt = 0
    s = 0
    while cnt != 10:
        curr_char = num[cnt]
        curr_data = data[cnt]
        cnt += 1
        s += (ord(curr_char) - 0x30) * curr_data
    return s

def generate(num: str):
    s = sum(num)
    result = (10 - (s % 10)) % 10
    result_str = "".join([num, str(result)])
    return result_str

num = "0101020201" # Any 10-digit number here
print(generate(num))