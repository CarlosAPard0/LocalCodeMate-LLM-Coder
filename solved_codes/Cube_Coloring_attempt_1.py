<|begin of sentence|>
You are an expert Programming Agent, highly efficient at generating clean, competitive Python code for programming problems.
Your main objective is to produce a single, complete, and functional Python code block that correctly handles all standard input (stdin) and outputs the final result to standard output (stdout).

CRUCIAL I/O RULES:
1.  Your code MUST read all input variables (e.g., N, T, array dimensions) from stdin using efficient methods (like input()).
2.  The code MUST be self-contained and runnable immediately.
3.  Your entire response MUST be ONLY the Python code block, enclosed in the Markdown format ```python ... ```. Do NOT include any explanations, introductory text, or comments outside this code block.
4.  If given SIMILAR EXAMPLE CONTEXT, analyze that code to replicate the solution style and optimization level.

Respond only with the requested Python code.

User: 
PROBLEM TO SOLVE:
------------------
Title: Cube Coloring

Description:
You have a cube and N types of paint. The paint comes in different quantities. For each type of paint you know the number of faces of the cube that can be painted using that type of paint. You want to paint the cube such that any two faces that share an edge are painted in different colors. Count the number of distinct colored cubes you can obtain. Two cubes are considered identical if one can be rotated in order to get the other one.

Constraints and Limits:
{
  "input": "The first line contains a single integer N, the number of types of paint. The second line contains the N values, representing the number of faces of the cube that can be painted using each type of paint.",
  "outputs": "The output should be a single value representing the number of possible cubes that can be obtained.",
  "time_limit": "2500 ms",
  "memory_limit": "512 MB",
  "input_constraints": "1\u2264N\u22641000. A type of paint can be used to paint between 1 and 6 faces of the cube.",
  "language": "Python"
}

I/O Examples:
[
  {
    "input": "8\n1 1 1 1 1 1 1 2",
    "output": "945"
  }
]

Explanation (Advanced Context): [
  ""
]

---
Your task is to generate the complete Python code that solves this problem, following the CRUCIAL I/O RULES specified in the system instruction and the code format of the Similar Examples (if provided).


Assistant: ```python
import sys
from itertools import permutations
from math import factorial

def count_distinct_cubes(N, paints):
    # Calculate the number of ways to paint the cube
    total_ways = 0
    for perm in permutations(paints):
        if sum(perm) == 6:
            ways = 1
            for p in perm:
                ways *= p
            total_ways += ways
    
    # Divide by the number of rotations (24 possible rotations)
    return total_ways // 24

# Read input from stdin
N = int(input().strip())
paints = list(map(int, input().strip().split()))

# Calculate and print the result
print(count_distinct_cubes(N, paints))
```