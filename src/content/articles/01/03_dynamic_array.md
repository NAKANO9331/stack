---
title: 01-3. 動態陣列與均攤分析
order: 3
description: 動態陣列以倍增容量支援尾端插入；以均攤分析證明 append 的均攤成本為 O(1)，並實作擴容、縮容與邊界檢查
tags:
  - 動態陣列
  - 均攤分析
  - 基礎
date: '2026-12-06'
draft: false
---

# 動態陣列與均攤分析

一般的陣列一配置就固定大小。Python 的 `list`、C++ 的 `vector`、Java 的 `ArrayList` 都是**動態陣列**：支援連續的 `append`，並自動擴充容量。

動態陣列維護兩個值：已配置的空間稱為**容量**（capacity），實際使用的元素個數稱為**大小**（size）。`append` 時若仍有空位則直接寫入；**容量已滿時，配置兩倍大的新空間，並複製所有既有元素**。

<array-viz data-id="dynamic-array"></array-viz>

## 1. 實作

```python
class DynamicArray:
    def __init__(self):
        self._cap = 1
        self._size = 0
        self._data = [None] * self._cap

    def __len__(self):
        return self._size

    def _resize(self, new_cap):
        new_data = [None] * new_cap
        for i in range(self._size):          # 複製：O(size)
            new_data[i] = self._data[i]
        self._data, self._cap = new_data, new_cap

    def append(self, x):
        if self._size == self._cap:
            self._resize(2 * self._cap)      # 滿了就加倍
        self._data[self._size] = x
        self._size += 1

    def pop(self):
        if self._size == 0:
            raise IndexError('pop from empty array')
        self._size -= 1
        x = self._data[self._size]
        self._data[self._size] = None        # 讓物件可以被回收
        if 0 < self._size <= self._cap // 4:
            self._resize(self._cap // 2)     # 只剩四分之一才縮成一半
        return x

    def _check(self, i):
        if not 0 <= i < self._size:
            raise IndexError(f'index {i} out of range')

    def __getitem__(self, i):
        self._check(i)
        return self._data[i]

    def __setitem__(self, i, x):
        self._check(i)
        self._data[i] = x

    def capacity(self):
        return self._cap
```

C++ 版本：

```cpp
template <class T>
class DynamicArray {
    T* data = new T[1];
    size_t sz = 0, cap = 1;
    void resize(size_t newCap) {
        T* nd = new T[newCap];
        for (size_t i = 0; i < sz; i++) nd[i] = data[i];
        delete[] data;
        data = nd;
        cap = newCap;
    }
public:
    ~DynamicArray() { delete[] data; }
    void push_back(const T& x) {
        if (sz == cap) resize(2 * cap);
        data[sz++] = x;
    }
    void pop_back() {
        if (sz == 0) throw out_of_range("empty");
        --sz;
        if (sz > 0 && sz <= cap / 4) resize(cap / 2);
    }
    T& at(size_t i) {
        if (i >= sz) throw out_of_range("index");
        return data[i];
    }
    size_t size() const { return sz; }
    size_t capacity() const { return cap; }
};
```

（教學用的簡化版本：沒有處理複製建構等細節。實務上直接用 `std::vector`。）

## 2. 均攤分析

假設從空的開始 `append` n 次。擴容發生在大小為 1、2、4、8、…、直到 < n 的時候，每次複製當時的全部元素：

```
1 + 2 + 4 + … + 2^k < 2 · 2^k ≤ 2n
```

**總共複製不到 2n 次**，加上 n 次放入，總成本 O(n)，平均每次 **O(1)**。這就是**均攤**（amortized）O(1)：個別一次可能很慢（O(n)），但平均下來很快。

**必須「乘以倍數」而不是「加固定數量」的原因**：如果每次只多 10 格，擴容發生在 10、20、30、… 時，複製總數是 `10 + 20 + … ≈ n² / 20`，變成 O(n²)。

## 3. 縮容門檻

如果「少於一半就縮成一半」，恰好在臨界點反覆 `append`、`pop` 時，每次都會觸發擴容或縮容，每次 O(n)。等到只剩**四分之一**才縮成一半，縮完後還有一半的空位，必須再操作許多次才會再觸發，均攤仍是 O(1)。

## 4. 實務上的注意事項

- **事先知道大小就先配置**：C++ 的 `v.reserve(n)`，Python 的 `[0] * n`，可以避免多次擴容。
- **在開頭插入或刪除是 O(n)**：`list.insert(0, x)`、`list.pop(0)` 要搬動全部元素。需要兩端操作時用 `collections.deque`。
- **擴容會讓舊的指標／迭代器失效**（C++）：擴容後資料搬到新位置，之前取得的 `&v[0]`、迭代器都不能再用。

### 例題：[1929. Concatenation of Array](https://leetcode.com/problems/concatenation-of-array/)

回傳 `nums` 接上自己（長度 2n）。事先知道大小，直接配置好再填，避免擴容：

```python
def get_concatenation(nums):
    n = len(nums)
    ans = [0] * (2 * n)
    for i, x in enumerate(nums):
        ans[i] = ans[i + n] = x
    return ans
```

## 5. 複雜度

| 項目 | 時間 | 空間 |
|---|---|---|
| 索引存取 | O(1) | O(1) |
| `append`、`pop`（尾端） | 均攤 O(1)，單次最壞 O(n) | 擴容時 O(n) |
| 中間插入、刪除 | O(n) | O(1) |

## 6. 常見錯誤

1. **擴容用加法而不是乘法**：退化成 O(n²)。
2. **縮容的門檻和擴容一樣**：在臨界點來回操作會一直搬資料。
3. **沒有檢查索引邊界**：讀到沒有初始化的位置（Python 的負索引更會悄悄繞到尾端）。
4. **C++ 擴容後還在用舊的迭代器**：未定義行為。

## 練習

- [1929](https://leetcode.com/problems/concatenation-of-array/)（本篇例題）
- [1480. Running Sum of 1d Array](https://leetcode.com/problems/running-sum-of-1d-array/)：原地修改陣列
- [27. Remove Element](https://leetcode.com/problems/remove-element/)：原地刪除，見[同向雙指標](/articles/03/04_same_direction_two_pointers)

下一篇：[01-4 雜湊表的原理與實作](/articles/01/04_hashmap)。
