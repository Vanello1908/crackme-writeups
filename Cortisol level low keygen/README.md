# Info
**Cortisol level low keygen**:\
    - Difficulty: 1.5\
    - Platform: Unix/Linux\
    - [Link](https://crackmes.one/crackme/6a400d20a4b247348ae806cf)\
    - Tools: Ghidra & Fedora & Python 3

# Solution

All addresses will be presented as VA(Virtual Address)

Firstly, we start this crackme and test different inputs, as result, we can see 2 strings for next inputs:
```
asasasasas - "Bro, NUMBER!!!"
123123123 - "What is this? Wrong number?"
```
This will be our entry point

Search for xrefs in Ghidra and see, that they are used in function at 0x001011d0
Valuable parts here(decompiled pseudocode):
```cpp
std::operator>>((istream *)std::cin,(string *)&local_68);
...
pcVar2 = local_68;
do {
    if (9 < (int)*pcVar2 - 0x30U) {
        poVar3 = std::operator<<((ostream *)std::cout,"Bro, NUMBER!!!");
        goto LAB_00101257;
    }
    pcVar2 = pcVar2 + 1;
} while (local_68 + local_60 != pcVar2);
```
We can see here that local_68 is pointer to string buffer, pcVar2 becomes this pointer too, and we are checking in loop if *pcVar2 - 0x30 greater than 9 and if it is, program prints "Bro, NUMBER!!!"
From ASCII table we determine, that 0x30 is symbol "0" and 0x39 is "9", so we can be sure, that program accepts only symbols between 0x30...0x39 -> "0"..."9" -> only numbers

Next part:
```cpp
std::__cxx11::string::string(local_48,(string *)&local_68);
cVar1 = FUN_00101440(local_48);
std::__cxx11::string::_M_dispose();
if (cVar1 == '\0') {
    std::operator<<((ostream *)std::cout,"What is this? Wrong number");
}
else {
    std::operator<<((ostream *)std::cout,"Ok, Ok you are not that dumb. :3");
}
```
We copy input string to local_48 and pass it to FUN_00101440(function at 0x00101440). From this we can tell, that local_48 is string* and function accepts it. Also, we see that returned result of that function is used to determine output of program, so that is our checking logic and we can change signature of that function to `bool CHECK(string *param_1)`, because "cVar1 == '\0'" is check if variable is 0 or simply false

Pseudocode of that function:
```cpp
bool CHECK(string *param_1)
{
  char *pcVar1;
  int *piVar2;
  int iVar3;
  long lVar4;
  bool bVar5;

  bVar5 = false;
  if (*(long *)(param_1 + 8) == 0xb) {
    lVar4 = 0;
    iVar3 = 0;
    do {
      pcVar1 = (char *)(*(long *)param_1 + lVar4);
      piVar2 = &DAT_00104020 + lVar4;
      lVar4 = lVar4 + 1;
      iVar3 = iVar3 + (*pcVar1 + -0x30) * *piVar2;
    } while (lVar4 != 10);
    bVar5 = (((iVar3 / 10) * 10 - iVar3) + 10U) % 10 == (int)*(char *)(*(long *)param_1 + 10) - 0x30U;
  }
  return bVar5;
}
```
First interesting part is `if (*(long *)(param_1 + 8) == 0xb)`, if we fail this check - function returns false. We are accessing field in string struct with size of 8 bytes and with offset 8 and check if it is equal to 0xb(11 in decimal). After little browsing we can determine that std::string has next structure
struct basic_string {
    char* _M_p;           // pointer to data
    size_t _M_length;     // string length
    size_t _M_capacity;   // capacity
};
so param_1 + 8 is length of string, so program accepts only strings with 11 symbols(0xb = 11 in decimal)

Next we have do-while loop, where lVar4 is counter, pcVar1 is pointer to current character(base param_1 + offset lVar4), iVar3 is some sum of first 10 symbols and piVar2 is element in some static defined array at address 0x00104020. After renaming variables
```cpp
bool CHECK(string *param_1)
{
  int sum;
  long cnt;
  bool result;
  char *curr_char;
  int *curr_data;

  result = false;
  if (*(long *)(param_1 + 8) == 0xb) {
    cnt = 0;
    sum = 0;
    do {
      curr_char = (char *)(*(long *)param_1 + cnt);
      curr_data = &DATA + cnt;
      cnt = cnt + 1;
      sum = sum + (*curr_char + -0x30) * *curr_data;
    } while (cnt != 10);
    result = (((sum / 10) * 10 - sum) + 10U) % 10 == (int)*(char *)(*(long *)param_1 + 10) - 0x30U;
  }
  return result;
}
```
From disassembly, part "* *curr_data" is
00101467 0f af 04 97     IMUL       EAX,dword ptr [param_1 + RDX*0x4]=>DATA
So elements in data are double words(4 bytes). If we navigate to place where DATA is and change first 40 bytes(10 dwords) to dword type, we will have next picture
```asm
                             DATA                                            XREF[2]:     CHECK:00101454(*),
                                                                                          CHECK:00101467(R)
        00104020 01 00 00 00     ddw        1h
        00104024 03 00 00 00     ddw        3h
        00104028 07 00 00 00     ddw        7h
        0010402c 09 00 00 00     ddw        9h
        00104030 01 00 00 00     ddw        1h
        00104034 03 00 00 00     ddw        3h
        00104038 07 00 00 00     ddw        7h
        0010403c 09 00 00 00     ddw        9h
        00104040 01 00 00 00     ddw        1h
        00104044 03 00 00 00     ddw        3h
```
so curr_data iterates through array `[1, 3, 7, 9, 1, 3, 7, 9, 1, 3]`
And at last we have computation of some sum: 
`sum = sum + (*curr_char + -0x30) * *curr_data;`
and check after loop:
`result = (((sum / 10) * 10 - sum) + 10U) % 10 == (int)*(char *)(*(long *)param_1 + 10) - 0x30U;`
From this we can see, that 11th number `(param_1 + 10) - 0x30` should be equal to `(((sum / 10) * 10 - sum) + 10U) % 10`.
`(sum / 10) * 10` is actually replacing the last number with zero, creating number in format XXXXXX0 which will be less or equal than sum, so after "- sum" we will have the same as 0 - (sum % 10) because all other digits are equal. With part `+ 10U) % 10` we can simplify it to `(10 - (sum % 10)) % 10`, because we have already taken the last digit, so result will be only 1 digit. So we can simplify this long checker to
`result = (10 - (sum % 10)) % 10 == (param_1 + 10) - 0x30`
And now we can create keygen with Python. Firstly we need any 10-digit number
```py
num = "0101020201"
```
compute its sum
```py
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
```
and generate last digit based on sum
```py
def generate(num: str):
    s = sum(num)
    result = (10 - (s % 10)) % 10
    result_str = "".join([num, chr(result + 0x30)])
    return result_str
```
And full code will be
```py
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
```
And for number "0101020201" it will generate "01010202011" which is correct

```
01010202011
Ok, Ok you are not that dumb. :3
```

Thanks for reading!