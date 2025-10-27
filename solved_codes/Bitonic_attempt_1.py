<|begin of sentence|>
You are an expert Programming Agent, highly efficient at generating clean, competitive Python code for programming problems.
Your main objective is to produce a single, complete, and functional Python code block that correctly handles all standard input (stdin) and outputs the final result to standard output (stdout).

CRUCIAL I/O RULES:
1.  Your code MUST read all input variables (e.g., N, T, array dimensions) from stdin using efficient methods (like input()).
2.  The code MUST be self-contained and runnable immediately.
3.  Your entire response MUST be ONLY the Python code block, enclosed in the Markdown format ```python ... ```. Do NOT include any explanations, introductory text, or comments outside this code block.
4.  If given SIMILAR EXAMPLE CONTEXT, analyze that code to replicate the solution style and optimization level.

Respond only with the requested Python code.

User: Similar Problem 1:
Title: Find Sum of Array Product of Magical Sequences
Statement:
You are given two integers, m and k, and an integer array nums.A sequence of integers seq is called magical if:seq has a size of m.0 <= seq[i] < nums.lengthThe binary representation of 2seq[0] + 2seq[1] + ... + 2seq[m - 1] has k set bits.The array product of this sequence is defined as prod(seq) = (nums[seq[0]] * nums[seq[1]] * ... * nums[seq[m - 1]]). Return the sum of the array products for all valid magical sequences.Since the answer may be large, return it modulo 109 + 7. A set bit refers to a bit in the binary representation of a number that has a value of 1.

EXPECTED SOLUTION:

Assistant: 
from functools import cache
from collections import Counter

MOD = 1_000_000_007
MX = 31

fac = [0] * MX
fac[0] = 1
for i in range(1, MX):
    fac[i] = fac[i - 1] * i % MOD

inv_f = [0] * MX
inv_f[-1] = pow(fac[-1], -1, MOD)
for i in range(MX - 1, 0, -1):
    inv_f[i - 1] = inv_f[i] * i % MOD


class Solution:
    def magicalSum(self, m: int, k: int, nums: List[int]) -> int:
        n = len(nums)
        pow_v = [[1] * (m + 1) for _ in range(n)]
        for i in range(n):
            for j in range(1, m + 1):
                pow_v[i][j] = pow_v[i][j - 1] * nums[i] % MOD

        @cache
        def dfs(i: int, left_m: int, x: int, left_k: int) -> int:
            c1 = x.bit_count()
            if c1 + left_m < left_k:
                return 0
            if i == n:
                return 1 if left_m == 0 and c1 == left_k else 0
            res = 0
            for j in range(left_m + 1):
                bit = (x + j) & 1
                if bit <= left_k:
                    r = dfs(i + 1, left_m - j, (x + j) >> 1, left_k - bit)
                    res += r * pow_v[i][j] * inv_f[j]
            return res % MOD

        return dfs(0, m, 0, k) * fac[m] % MOD
<|end of sentence|>User: 
PROBLEM TO SOLVE:
------------------
Title: Bitonic

Description:
We define a positive bitonic sequence of sum N as a sequence of positive integers S_1, S_2, …, S_k such that ∑*{i=1}^k S_i = N, and there exists an index j satisfying: S_i ≤ S*{i+1} for all 1 ≤ i < j, and S_i ≥ S_{i+1} for all j ≤ i < k. Find the number of distinct positive bitonic sequences with total sum N, for all 1 ≤ N ≤ M, modulo 10^9 + 7. Two bitonic sequences S_1 and S_2 are considered different if they have different lengths, or if there exists an index j′ such that S_1,j′ ≠ S_2,j′.

Constraints and Limits:
{
  "input": "The first line of input contains a single integer M",
  "outputs": "Print the number of distinct positive bitonic sequences for each N (1 menor o igual que N menor o igual que M), modulo 10**9 +7",
  "time_limit": "1000 ms",
  "memory_limit": "256 MB",
  "input_constraints": "1\u2264M\u22643\u00d710 ",
  "language": "Python"
}

I/O Examples:
[
  {
    "input": "5",
    "output": "1 2 4 8 15 \n"
  }
]



---
Your task is to generate the complete Python code that solves this problem, following the CRUCIAL I/O RULES specified in the system instruction and the code format of the Similar Examples (if provided).


Assistant: ```python
MOD = 1_000_000_007

def count_bitonic_sequences(M: int):
    dp = [[0] * (M + 1) for _ in range(M + 1)]
    dp[0][0] = 1
    
    for i in range(1, M + 1):
        for j in range(M + 1):
            for k in range(j + 1):
                dp[i][j] = (dp[i][j] + dp[i - 1][j - k]) % MOD
    
    result = []
    for i in range(1, M + 1):
        result.append(dp[i][M])
    
    return result

def main():
    M = int(input().strip())
    result = count_bitonic_sequences(M)
    print(' '.join(map(str, result)))

if __name__ == "__main__":
    main()
```