# Bit and Value Model

**Status:** exploratory draft

## Keep three questions separate

### 1. Symbol vocabulary

The language is expected to have 88 distinct symbols. A symbol identifier could be represented internally as an integer from 0 through 87.

### 2. Numeric representation

A radix-88 number system is one possible design, but it is not automatically implied by having 88 symbols. Radix 88 would use digits 0–87 in positional notation.

### 3. Computational state and logic

The VM may eventually explore 88-valued state or multi-valued logic. This does not mean every value is a Boolean truth value. The 88 states could represent data, selectors, statuses, or other semantic values.

## Information content

A choice among 88 equally likely symbols carries:

\[
\log_2(88) \approx 6.459
\]

bits of information. This is an information-theoretic observation, not a requirement that the VM use a particular physical or memory representation.

## Initial implementation approach

A conventional host implementation can use 64-bit registers and memory while defining an explicit `Value88` domain for values 0–87. This provides a practical baseline without closing off a more native multi-valued architecture later.

## Experiments

- Compare binary storage of symbol IDs with packed radix-88 sequences.
- Explore whether 88-valued operations provide useful semantics beyond symbol encoding.
- Define conversion and overflow rules before using radix-88 arithmetic.
- Keep representation tests separate from VM instruction tests.
