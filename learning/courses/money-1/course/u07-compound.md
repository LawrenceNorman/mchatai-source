## problem

"Interest on interest" sounds like a slogan. It is one line of arithmetic, repeated. Until you have run that line yourself, a sentence like "it doubles in fourteen years" is something you take on trust.

This unit runs the line: for one sum, for a deposit made every month, and for a debt, where the same arithmetic works against you.

## example: The interest earned interest

It is July. The cushion has been in its new account for two months. Rosa notices something small on the statement. In the first month the account paid $7.29. In the second it paid a little more, and part of the reason was that the $7.29 was now earning too.

```
the first month = $2,500 × 3.50% ÷ 12 ≈ $7.29
```

She wants to see what that does over a long time. They take a round sum, $1,000, and a round rate, 5% a year. The 5% is an assumption that shows the shape. No account promises it.

## idea

**Simple, then compound.** Put $1,000 away at 5%. The first year pays $50. If you take the $50 out every year, every year pays $50. That is simple interest.

Leave the $50 in, and the second year pays 5% of $1,050. **Compound interest** is interest earned on the principal and on the interest already earned.

**One multiplication.** Growing by 5% is the same as multiplying by 1.05. Each further year is one more multiplication. So after a number of years, the sum has been multiplied by 1.05 that many times. That multiplier is the **growth factor**.

| Years | At 3% | At 5% | At 7% |
|---|---|---|---|
| 10 | 1.34 | 1.63 | 1.97 |
| 20 | 1.81 | 2.65 | 3.87 |
| 30 | 2.43 | 4.32 | 7.61 |

**Time does the work.** Read down any column. The factor does not rise by the same amount each decade. It rises by more each time, because each decade starts from a bigger sum.

[[f1]]

**The rule of 72.** For a quick estimate, divide 72 by the yearly rate. The answer is roughly the number of years a sum takes to double.

**A deposit every month.** Most people do not have a lump sum. They have a little each month. Every deposit starts its own compounding on the day it arrives, and the early ones run the longest.

**It runs both ways.** A debt compounds against you by the same line. That is unit 4, seen from here.

## worked

**Three years by hand.**

```
after year 1 = $1,000 × 1.05 = $1,050.00
after year 2 = $1,050.00 × 1.05 = $1,102.50
after year 3 = $1,102.50 × 1.05 ≈ $1,157.63
interest in year 3 = $1,157.63 − $1,102.50 = $55.13
```

The third year paid $55.13, where simple interest would still pay $50.

**Decades in one step.**

```
after 10 years = $1,000 × 1.05^10 ≈ $1,628.89
after 20 years = $1,000 × 1.05^20 ≈ $2,653.30
after 30 years = $1,000 × 1.05^30 ≈ $4,321.94
gained in the first 20 years = $2,653.30 − $1,000 = $1,653.30
gained in the last 10 years = $4,321.94 − $2,653.30 = $1,668.64
```

The last ten years add more than the first twenty.

**The rule of 72, checked.**

```
years to double at 6% = 72 ÷ 6 = 12
twelve years at 6% = 1.06^12 ≈ 2.01
```

**$200 every month.** Suppose $200 goes in at the end of each month, at 5% a year, with interest added monthly. There is no short line for this, so I ran it: $31,056.46 after 10 years, $82,206.73 after 20, and $166,451.73 after 30.

```
paid in over 30 years = 30 × 12 × $200 = $72,000
interest over 30 years = $166,451.73 − $72,000 = $94,451.73
```

More than half of the final sum is interest.

**Starting ten years later.** That is the 20-year figure.

```
given up by waiting = $166,451.73 − $82,206.73 = $84,245.00
deposits not made = 10 × 12 × $200 = $24,000
```

Ten years of waiting skips $24,000 of deposits and gives up $84,245.

**The card, the other way.** At an APR of 24%, a balance grows by 2% a month if nothing is paid.

```
a year of 2% a month = 1.02^12 ≈ 1.268
```

So an untouched balance grows by 26.8% in a year, and not by 24%.

## yourTurn

1. Grow $2,000 at 4% for two years, one year at a time.
2. Use the table to grow $5,000 at 5% for 20 years.
3. By the rule of 72, about how long does a sum take to double at 4%? At 9%?
4. Two savers each put in $36,000 in all, at 5% a year. One saves $100 a month for 30 years and ends with $83,225.86. The other saves $300 a month for 10 years and ends with $46,584.68. Why is the first so far ahead?

## today

Every savings statement shows this unit in small. The interest line is a little larger each month even when you add nothing, because last month's interest is now part of the balance.

The Securities and Exchange Commission keeps a free compound interest calculator on its Investor.gov site. It asks for a starting sum, a monthly amount, a number of years and an estimated rate. Notice the word "estimated". The same site warns that past performance does not predict future returns. The arithmetic is certain. The rate you feed it never is.

## next

A sum that grows at 5% is not 5% richer each year if prices rise too. Unit 8 puts rising prices into the same arithmetic.
